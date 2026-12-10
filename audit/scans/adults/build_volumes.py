import json,re,pandas as pd,os
H=os.path.dirname(os.path.abspath(__file__))
q=pd.read_csv(f'{H}/queue.csv',dtype={'subject':str}).drop(columns=['url','prio'])
rows=[]
for l in open(f'{H}/results.jsonl'):
    j=json.loads(l); r=dict(dataset=j['dataset'],subject=j['subject'])
    qc={'qc_'+re.sub(r'[^a-z0-9]+','_',k.lower()).strip('_'):v for k,v in j['qc'].items()}
    r.update(qc); r['qc_min']=min(j['qc'].values()); r['qc_flag_lt_0.65']=r['qc_min']<0.65
    r['window_fit_ok']=j['crop_fit_ok']; r['brainstem_clipped']=j.get('brainstem_clipped',False); r['seg_seconds']=j['t_seg']
    v=dict(j['vol']); r['total_intracranial_volume_mm3']=v.pop('total intracranial')
    for k,x in v.items(): r['vol_'+re.sub(r'[^a-z0-9]+','_',k.lower()).strip('_')]=x
    rows.append(r)
d=q.merge(pd.DataFrame(rows),on=['dataset','subject'])
d.insert(8,'tool','SynthSeg'); d.insert(9,'version','2.0 (FreeSurfer 7.4.1 mri_synthseg, --parc --crop 160 192 160, no --robust)')
d.to_csv(f'{H}/volumes.csv',index=False)
print(d.groupby(['dataset','diagnosis']).size()); print('QC<0.65:',d['qc_flag_lt_0.65'].sum(),' window not fit:',(~d.window_fit_ok).sum(),' cols',d.shape[1])
