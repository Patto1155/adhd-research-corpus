import json,re,pandas as pd
d=pd.read_csv('/home/user/scans_raw/merged_long.csv',low_memory=False,dtype={'subject':str})
k=json.load(open('adhd200_t1_keys.json'))
rows=[]
for site,keys in k.items():
    for key in keys:
        m=re.search(r'/sub-(\d+)/ses-(\d+)/anat/.*run-(\d+)',key)
        if m: rows.append((site,m.group(1),int(m.group(3)),key))
s=pd.DataFrame(rows,columns=['site','subject','run','key']).sort_values('run').drop_duplicates(['site','subject'])
a=d[(d.dataset=='ADHD200')&d.site.isin(k)].merge(s,on=['site','subject'])
a=a[a.aseg_L_Hippocampus_vol.notna()&a.age.notna()]
print(a.groupby(['site','diagnosis']).size())
sel=[]
for (site,dx),g in a.groupby(['site','diagnosis']):
    if dx not in('ADHD','control'):continue
    sel.append(g.sample(min(len(g),20),random_state=1))
sel=pd.concat(sel)
sel[['site','subject','age','sex','diagnosis','key']].to_csv('child_subset.csv',index=False)
print(sel.groupby(['site','diagnosis']).size())
