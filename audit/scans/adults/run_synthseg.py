"""Resumable SynthSeg runner. One scan at a time (peak RAM ~13 GB, so no parallelism).
Per scan: download -> resample to 1 mm RAS (nibabel) and cut a 192x224x192 box centred on the estimated brain centre
(head-mask centroid in LR/AP, vertex-82mm in SI) -> mri_synthseg --parc --qc --vol --threads 4 --cpu --crop 160 192 160
-> verify labelled voxels stay >=3 vox inside the 160x192x160 window, else re-centre on the labelled bbox and re-run (max 3 passes)
-> parse -> delete NIfTI + seg.
Why: SynthSeg on CPU needs ~13 GB at its default 192^3 window (container limit ~14 GB; OOM-killed). A fixed centred window truncated the frontal lobe in test scans.
Appends one JSON line per scan to results.jsonl; failures to failures.jsonl. Re-running skips finished scans."""
import json,os,subprocess,time,shutil,csv,sys
import pandas as pd, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
FSH='/home/user/scans_raw/fs/freesurfer'; W='/home/user/scans_raw/work/run'; os.makedirs(W,exist_ok=True)
CROP=[160,192,160]
q=pd.read_csv(f'{HERE}/queue.csv',dtype={'subject':str}).sort_values('prio',kind='stable')
done=set()
if os.path.exists(f'{HERE}/results.jsonl'):
    for l in open(f'{HERE}/results.jsonl'): j=json.loads(l); done.add((j['dataset'],j['subject']))
env=dict(os.environ,FREESURFER_HOME=FSH)
def log(*a): print(time.strftime('%F %T'),*a,flush=True)
def fail(r,why):
    log('FAIL',r.dataset,r.subject,why)
    open(f'{HERE}/failures.jsonl','a').write(json.dumps(dict(dataset=r.dataset,subject=r.subject,url=r.url,why=why))+'\n')
n=0
for _,r in q.iterrows():
    if (r.dataset,r.subject) in done: continue
    n+=1; f=f'{W}/in.nii.gz'
    for x in os.listdir(W): os.remove(f'{W}/{x}')
    t0=time.time()
    ok=False
    for att in range(4):
        c=subprocess.run(['curl','-sS','-f','-m','300','-o',f,r.url],capture_output=True,text=True)
        if c.returncode==0 and os.path.getsize(f)>100000: ok=True;break
        time.sleep(5)
    if not ok: fail(r,'download: '+c.stderr.strip()[:200]); continue
    t1=time.time()
    import nibabel as nib
    from nibabel.processing import resample_to_output
    img=resample_to_output(nib.load(f),1.0,order=1)
    d=np.asarray(img.dataobj,dtype=np.float32); d[~np.isfinite(d)]=0
    thr=0.15*np.percentile(d[d>0],99.5) if (d>0).any() else 1
    m=d>thr; ii=np.argwhere(m)
    lo_,hi_=np.percentile(ii,0.2,axis=0),np.percentile(ii,99.8,axis=0)
    cen=np.array([(lo_[0]+hi_[0])/2,(lo_[1]+hi_[1])/2,hi_[2]-82.0])
    BOX=np.array([192,224,192]); WIN=np.array(CROP); passes=0; okfit=False
    while passes<3:
        passes+=1
        c0=np.round(cen).astype(int); b0=c0-BOX//2
        pad=np.maximum(0,np.maximum(-b0,b0+BOX-np.array(d.shape))); dp=np.pad(d,[(p,p) for p in pad]); b1=b0+pad
        box=dp[b1[0]:b1[0]+BOX[0],b1[1]:b1[1]+BOX[1],b1[2]:b1[2]+BOX[2]]
        aff=img.affine.copy(); aff[:3,3]=img.affine[:3,:3]@(b0.astype(float))+img.affine[:3,3]
        nib.save(nib.Nifti1Image(box,aff),f'{W}/box.nii.gz')
        for x in ('seg.nii.gz','vol.csv','qc.csv'):
            if os.path.exists(f'{W}/{x}'): os.remove(f'{W}/{x}')
        cmd=[f'{FSH}/bin/fspython',f'{FSH}/python/scripts/mri_synthseg','--i',f'{W}/box.nii.gz','--o',f'{W}/seg.nii.gz','--parc','--vol',f'{W}/vol.csv','--qc',f'{W}/qc.csv','--threads','4','--cpu','--crop',*map(str,CROP)]
        c=subprocess.run(cmd,env=env,capture_output=True,text=True)
        if not (os.path.exists(f'{W}/vol.csv') and len(pd.read_csv(f'{W}/vol.csv'))==1 and os.path.exists(f'{W}/qc.csv') and len(pd.read_csv(f'{W}/qc.csv'))==1): break
        seg=np.asarray(nib.load(f'{W}/seg.nii.gz').dataobj)>0
        if seg.shape!=tuple(BOX): break
        nz=np.argwhere(seg); lo,hi=nz.min(0),nz.max(0)
        wlo=BOX//2-WIN//2; whi=wlo+WIN-1
        margin=int(min((lo-wlo).min(),(whi-hi).min()))
        if margin>=3: okfit=True;break
        # shift centre toward the side(s) that hit the window edge
        shift=np.zeros(3)
        for k in range(3):
            if lo[k]-wlo[k]<3: shift[k]-=max(8,3-(lo[k]-wlo[k])+6)
            if whi[k]-hi[k]<3: shift[k]+=max(8,3-(whi[k]-hi[k])+6)
        cen=cen+shift
    try:
        vol=pd.read_csv(f'{W}/vol.csv'); qc=pd.read_csv(f'{W}/qc.csv')
        assert len(vol)==1 and len(qc)==1 and seg.shape==tuple(BOX)
    except Exception as e:
        fail(r,f'synthseg rc={c.returncode}: {c.stderr.strip()[-200:]}'); continue
    t2=time.time()
    s=nib.load(f'{W}/seg.nii.gz')
    rec=dict(dataset=r.dataset,subject=r.subject,qc=qc.iloc[0,1:].astype(float).to_dict(),vol=vol.iloc[0,1:].astype(float).to_dict(),
             crop_margin_vox=margin,crop_fit_ok=bool(okfit),passes=passes,t_download=round(t1-t0,1),t_seg=round(t2-t1,1),vox=list(map(int,nib.load(f).shape)),zoom=[round(float(z),2) for z in nib.load(f).header.get_zooms()])
    open(f'{HERE}/results.jsonl','a').write(json.dumps(rec)+'\n')
    for x in os.listdir(W): os.remove(f'{W}/{x}')
    log(f'ok {r.dataset} {r.subject} seg={t2-t1:.0f}s dl={t1-t0:.0f}s minqc={min(rec["qc"].values()):.2f} margin={margin:.0f} (#{n})')
log('DONE')
