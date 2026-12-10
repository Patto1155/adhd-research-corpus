"""Build data.json for the 3D brain visualiser from our own analysis outputs.
Mesh: fsaverage template downsampled to ico5 (10242 vertices/hemisphere), Desikan atlas.
Values: audit/scans/analysis/{group_comparison,region_extreme_pct,zscores}.csv
Usage: python3 build_data.py <fsaverage_dir> <out.json>
"""
import sys, json, csv, numpy as np, nibabel.freesurfer as fs
from mne.surface import _get_ico_surface
fsd, out = sys.argv[1], sys.argv[2]
A = '/home/user/adhd-research-corpus/audit/scans/analysis/'
N = 10242
tris = _get_ico_surface(5)['tris']
mesh = {}
for h in ('lh', 'rh'):
    pial, _ = fs.read_geometry(f'{fsd}/surf/{h}.pial')
    infl, _ = fs.read_geometry(f'{fsd}/surf/{h}.inflated')
    sulc = fs.read_morph_data(f'{fsd}/surf/{h}.sulc')[:N]
    lab, ctab, names = fs.read_annot(f'{fsd}/label/{h}.aparc.annot')
    names = [n.decode() for n in names]
    mesh[h] = dict(pial=np.round(pial[:N], 1).ravel().tolist(),
                   infl=np.round(infl[:N], 1).ravel().tolist(),
                   sulc=np.round(np.sign(sulc), 0).astype(int).tolist(),
                   lab=[names[l] if l >= 0 else 'unknown' for l in lab[:N]])
    # compress labels to indices
    uniq = sorted(set(mesh[h]['lab'])); mesh[h]['names'] = uniq
    mesh[h]['lab'] = [uniq.index(x) for x in mesh[h]['lab']]
mesh['tris'] = tris.ravel().tolist()
stats = {}
for r in csv.DictReader(open(A + 'group_comparison.csv')):
    stats[r['region']] = dict(d=round(float(r['d']), 3), lo=round(float(r['ci_lo']), 3),
                              hi=round(float(r['ci_hi']), 3), q=round(float(r['q_fdr']), 4))
for r in csv.DictReader(open(A + 'region_extreme_pct.csv')):
    if r['region'] in stats:
        stats[r['region']].update(pa=round(float(r['pct_adhd']), 1), pc=round(float(r['pct_ctrl']), 1))
rows = list(csv.DictReader(open(A + 'zscores.csv')))
cols = [c for c in rows[0] if c.endswith('_area') or c.endswith('_thickness')]
subs = [dict(dx=r['diagnosis'][0], z=[round(float(r[c]), 1) for c in cols]) for r in rows]
json.dump(dict(mesh=mesh, stats=stats, zcols=cols, subs=subs), open(out, 'w'), separators=(',', ':'))
print(len(subs), 'subjects', len(cols), 'cols', len(stats), 'stats')
