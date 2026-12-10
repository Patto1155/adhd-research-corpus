import pandas as pd,numpy as np,glob,os,re,sys
R='/home/user/scans_raw/'
HEMI={'lh':'L','rh':'R'}
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower().replace('proper','').replace('-proper',''))
ASEG=['LateralVentricle','InfLatVent','CerebellumWhiteMatter','CerebellumCortex','Thalamus','Caudate','Putamen','Pallidum','Hippocampus','Amygdala','Accumbensarea','VentralDC']
MID=['3rdVentricle','4thVentricle','BrainStem','CSF','CCPosterior','CCMidPosterior','CCCentral','CCMidAnterior','CCAnterior']
def aseg_cols(vals):
    """vals: dict normalised-name -> volume. normalised keys like leftthalamus, rightthalamus, brainstem"""
    o={}
    for h,hn in (('left','L'),('right','R')):
        for a in ASEG:
            k=h+norm(a)
            if k in vals: o[f'aseg_{hn}_{a}_vol']=vals[k]
    for a in MID:
        k=norm(a).replace('3rdventricle','thirdventricle').replace('4thventricle','fourthventricle')
        for kk in (norm(a),k):
            if kk in vals: o[f'aseg_{a}_vol']=vals[kk];break
    return o
def parse_aseg(f):
    vals={};etiv=np.nan;brainseg=np.nan
    for l in open(f):
        if l.startswith('# Measure EstimatedTotalIntraCranialVol'): etiv=float(l.split(',')[3])
        if l.startswith('# Measure BrainSeg,'): brainseg=float(l.split(',')[3])
        if l.startswith('#') or not l.strip(): continue
        p=l.split(); vals[norm(p[4])]=float(p[3])   # SegId NVoxels? cols: Index SegId NVoxels Volume_mm3 StructName
    o=aseg_cols(vals);o['eTIV']=etiv;o['BrainSegVol']=brainseg;return o
def parse_aparc(f,h):
    o={}
    for l in open(f):
        if l.startswith('#') or not l.strip(): continue
        p=l.split()
        if p[0] in('unknown','corpuscallosum'): continue
        o[f'{HEMI[h]}_{p[0]}_thickness']=float(p[4]); o[f'{HEMI[h]}_{p[0]}_area']=float(p[2])
    return o
rows=[]
# ---------- ADHD-200
SITE={1:'Peking',2:'Brown(Bradley)',3:'KKI',4:'NeuroIMAGE',5:'NYU',6:'OHSU',7:'Pittsburgh',8:'WashU'}
ph=[]
for f in sorted(glob.glob(R+'adhd200/pheno/*.csv')):
    d=pd.read_csv(f,na_values=['N/A',' ','-999']);d.columns=[c.strip() for c in d.columns];d=d.rename(columns={'ID':'ScanDir ID'});d['src']=os.path.basename(f);ph.append(d)
ph=pd.concat(ph).set_index('ScanDir ID')
for s in sorted(os.listdir(R+'adhd200/fs')):
    if not s.isdigit() or int(s) not in ph.index: continue
    p=ph.loc[int(s)]
    if str(p['DX'])=='pending': continue
    dx=int(float(p['DX']));
    r=dict(dataset='ADHD200',subject=s,site=SITE.get(int(p['Site'])),age=p['Age'],sex={1:'M',0:'F'}.get(p['Gender']) if pd.notna(p['Gender']) else None,
      diagnosis='control' if dx==0 else 'ADHD',adhd_subtype={0:'',1:'combined',2:'hyperactive-impulsive',3:'inattentive'}[dx],
      inattentive_score=p['Inattentive'],hyperactive_score=p['Hyper/Impulsive'],
      score_scale=f"ADHD200 'ADHD Measure' code {p['ADHD Measure']}" if pd.notna(p['ADHD Measure']) else '',session='',fs_version='FS5.3')
    d=R+'adhd200/fs/'+s+'/'
    r.update(parse_aseg(d+'aseg.stats'));r.update(parse_aparc(d+'lh.aparc.stats','lh'));r.update(parse_aparc(d+'rh.aparc.stats','rh'));rows.append(r)
# ---------- Penn LEAD ds007116
pp=pd.read_csv(R+'pennlead/participants.tsv',sep='\t').set_index('participant_id')
es=pd.read_csv(R+'pennlead/eswan_adhd.tsv',sep='\t',na_values=['n/a']);es=es[es.session_id=='ses-1'].set_index('participant_id')
for s in pp.index:
    d=f'{R}pennlead/fs/{s}/{s}_ses-1_'
    if not os.path.exists(d+'seg-aparc_surfacestats.tsv') or not os.path.exists(d+'seg-FreeSurfer_morph.tsv'): continue
    g=pp.loc[s,'study_group'];r=dict(dataset='PennLEAD_ds007116',subject=s,site='Penn',age=pp.loc[s,'age_months']/12,sex=pp.loc[s,'sex'],
      diagnosis={'ADHD':'ADHD','TD/NC':'control'}.get(g,'other'),adhd_subtype=('' if g!='PRO/CHR' else 'PRO/CHR group (psychosis/CHR; some may have dx_adhd=1)'),
      inattentive_score=es.loc[s,'eswan_adhd_inattention_total'] if s in es.index else np.nan,hyperactive_score=es.loc[s,'eswan_adhd_hyperactivity_impulsivity_total'] if s in es.index else np.nan,
      score_scale='ESWAN ADHD (-3..3 items summed; higher=less symptomatic? direction unverified)',session='ses-1',fs_version='FS7-ish (freesurfer-post)')
    m=pd.read_csv(d+'seg-FreeSurfer_morph.tsv',sep='\t').drop_duplicates('name')
    r.update(aseg_cols({norm(n):v for n,v in zip(m.name,m.volume_mm3)}))
    q=pd.read_csv(d+'desc-FreeSurfer_qc.tsv',sep='\t');r['eTIV']=q['estimatedtotalintracranialvol_etiv'].iloc[0];r['BrainSegVol']=q['brainseg_brainsegvol'].iloc[0]
    a=pd.read_csv(d+'seg-aparc_surfacestats.tsv',sep='\t')
    for _,x in a.iterrows():
        if x.structname in('unknown','corpuscallosum'):continue
        h='L' if x.hemisphere=='lh' else 'R';r[f'{h}_{x.structname}_thickness']=x.thickavg;r[f'{h}_{x.structname}_area']=x.surfarea
    rows.append(r)
df=pd.DataFrame(rows)
meta=['dataset','subject','site','session','age','sex','diagnosis','adhd_subtype','inattentive_score','hyperactive_score','score_scale','fs_version']
df=df[meta+[c for c in df.columns if c not in meta]]
df.to_csv(R+'merged_long.csv',index=False)
print(df.shape);print(df.groupby(['dataset','diagnosis']).size())
df['band']=pd.cut(df.age,[0,9.999,14.999,20.999,40.999,200],labels=['5-9','10-14','15-20','21-40','41+'])
print(df.groupby(['dataset','diagnosis','band'],observed=True).size().unstack(fill_value=0))
print(df.age.describe());print(df.isna().mean().sort_values().tail(8))
