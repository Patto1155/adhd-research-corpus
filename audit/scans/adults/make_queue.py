"""Build processing queue: UCLA ADHD adults, age/sex-matched controls first, remaining controls, then ADHD-200 child calibration subset."""
import pandas as pd, numpy as np
R='/home/user/scans_raw/'
p=pd.read_csv(R+'ucla/participants.tsv',sep='\t',na_values='n/a')
p=p[(p.T1w==1)&p.diagnosis.isin(['ADHD','CONTROL'])].copy()
p['sex']=p.gender
a=pd.read_csv(R+'ucla/asrs.tsv',sep='\t',na_values='n/a')[['participant_id','asrs_score','asrs_exclusionscore','asrs_flag']]
p=p.merge(a,on='participant_id',how='left')
adhd=p[p.diagnosis=='ADHD']; ctl=p[p.diagnosis=='CONTROL'].copy()
matched=[]
for _,r in adhd.sort_values('age').iterrows():
    c=ctl[(ctl.sex==r.sex)&~ctl.participant_id.isin(matched)]
    if len(c)==0: c=ctl[~ctl.participant_id.isin(matched)]
    matched.append(c.iloc[(c.age-r.age).abs().argsort().iloc[0]].participant_id)
rows=[]
def add(df,prio,ds):
    for _,r in df.iterrows():
        rows.append(dict(dataset=ds,subject=r.participant_id.replace('sub-',''),site='UCLA',age=r.age,sex=r.sex,diagnosis='ADHD' if r.diagnosis=='ADHD' else 'control',
          asrs_score=r.asrs_score,asrs_exclusionscore=r.asrs_exclusionscore,asrs_flag=r.asrs_flag,prio=prio,
          url=f"https://s3.amazonaws.com/openneuro.org/ds000030/{r.participant_id}/anat/{r.participant_id}_T1w.nii.gz"))
add(adhd,1,'UCLA_CNP_ds000030'); add(ctl[ctl.participant_id.isin(matched)],2,'UCLA_CNP_ds000030'); add(ctl[~ctl.participant_id.isin(matched)],3,'UCLA_CNP_ds000030')
c=pd.read_csv('child_subset.csv',dtype={'subject':str})
m=pd.read_csv(R+'merged_long.csv',low_memory=False,dtype={'subject':str})
m=m[m.dataset=='ADHD200'][['site','subject','inattentive_score','hyperactive_score']]
c=c.merge(m,on=['site','subject'],how='left')
for _,r in c.sample(frac=1,random_state=0).iterrows():
    rows.append(dict(dataset='ADHD200',subject=r.subject,site=r.site,age=r.age,sex=r.sex,diagnosis=r.diagnosis,asrs_score=np.nan,asrs_exclusionscore=np.nan,asrs_flag=np.nan,
      inattentive_score=r.inattentive_score,hyperactive_score=r.hyperactive_score,prio=4,url='https://fcp-indi.s3.amazonaws.com/'+r.key))
q=pd.DataFrame(rows); q.to_csv('queue.csv',index=False)
print(q.groupby(['dataset','prio','diagnosis']).size()); 
u=q[q.dataset!='ADHD200']; print(u[u.prio<3].groupby('diagnosis').agg(n=('age','size'),age=('age','mean'),male=('sex',lambda s:(s=='M').mean())))
