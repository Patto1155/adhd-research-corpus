import re,subprocess,sys,json
out={}
for site in ['KKI','NYU','OHSU']:
    keys=[];tok=None
    while True:
        u=f"https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/ADHD200/RawDataBIDS/{site}/sub-&max-keys=1000"
        if tok:
            from urllib.parse import quote; u+="&continuation-token="+quote(tok)
        x=subprocess.run(['curl','-s','-m','60',u],capture_output=True,text=True).stdout
        keys+=re.findall(r'<Key>([^<]*_T1w\.nii\.gz)</Key>',x)
        m=re.search(r'<NextContinuationToken>([^<]*)<',x)
        if not m: break
        tok=m.group(1).replace('&amp;','&')
    out[site]=keys; print(site,len(keys),file=sys.stderr)
json.dump(out,open('adhd200_t1_keys.json','w'))
