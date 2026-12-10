"""Adult (and SynthSeg child calibration) normative analysis on SynthSeg volumes.
Mirrors audit/scans/analysis/analysis.py where possible, on volumes instead of FreeSurfer area/thickness.
Per dataset: fit each region on CONTROLS (age, age^2, sex [+site]); controls scored out-of-fold (10-fold),
ADHD scored with the full control model; z = residual / control residual SD.
Primary: unadjusted for head size (as in the child analysis). Secondary: + TIV covariate.
Excludes scans with window_fit_ok == False."""
import json, numpy as np, pandas as pd
from scipy import stats
rng = np.random.default_rng(7)
v = pd.read_csv('../volumes.csv', dtype={'subject': str})
v = v[v.window_fit_ok.astype(bool)].copy()
# UCLA used two Siemens Trio scanners, unevenly by diagnosis (ADHD 20/41 on scanner 35426 vs controls 23/124): use as 'site'.
sc = pd.read_csv('ucla_scanner.csv', dtype={'subject': str}).set_index('subject').scanner
m = v.dataset.str.startswith('UCLA'); v.loc[m, 'site'] = v.loc[m, 'subject'].map(sc)
REG = [c for c in v.columns if c.startswith('vol_') and c not in ('vol_csf', 'vol_brain_stem')] + ['total_intracranial_volume_mm3']

def design(d, site, tiv):
    X = [np.ones(len(d)), d.age, d.age ** 2, (d.sex == 'M').astype(float)]
    if site:
        X += [(d.site == s).astype(float) for s in sorted(d.site.unique())[1:]]
    if tiv:
        X.append(d.total_intracranial_volume_mm3 / 1e6)
    return np.column_stack(X)

def zscores(d, site, tiv, cols):
    X = design(d, site, tiv); ctrl = (d.diagnosis == 'control').values
    Z = np.full((len(d), len(cols)), np.nan)
    ci = np.where(ctrl)[0]; folds = np.array_split(rng.permutation(ci), 10)
    for j, c in enumerate(cols):
        y = d[c].values.astype(float)
        b = np.linalg.lstsq(X[ctrl], y[ctrl], rcond=None)[0]; sd = np.std(y[ctrl] - X[ctrl] @ b, ddof=X.shape[1])
        Z[~ctrl, j] = (y[~ctrl] - X[~ctrl] @ b) / sd
        for f in folds:
            tr = np.setdiff1d(ci, f); bb = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
            s = np.std(y[tr] - X[tr] @ bb, ddof=X.shape[1]); Z[f, j] = (y[f] - X[f] @ bb) / s
    return Z, ctrl

def fdr(p):
    p = np.asarray(p); o = np.argsort(p); q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]; out = np.empty_like(q); out[o] = np.minimum(q, 1); return out

def jacc(E):
    E = E[E.any(1)]; n = len(E); s = []
    for i in range(n):
        inter = (E[i] & E[i + 1:]).sum(1); uni = (E[i] | E[i + 1:]).sum(1); s += list(inter / uni)
    return float(np.mean(s)) if s else float('nan')

def run(name, d, site, tiv):
    cols = [c for c in REG if not (tiv and c.startswith('total_intra'))]
    Z, ctrl = zscores(d, site, tiv, cols)
    za, zc = Z[~ctrl], Z[ctrl]; na, nc = len(za), len(zc)
    rows = []
    for j, c in enumerate(cols):
        a, b = za[:, j], zc[:, j]
        sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nc - 1) * b.var(ddof=1)) / (na + nc - 2)); dd = (a.mean() - b.mean()) / sp
        se = np.sqrt((na + nc) / (na * nc) + dd ** 2 / (2 * (na + nc)))
        rows.append(dict(region=c, d=dd, ci_lo=dd - 1.96 * se, ci_hi=dd + 1.96 * se, p=stats.ttest_ind(a, b).pvalue,
                         pct_adhd_extreme=100 * np.mean(np.abs(a) > 2), pct_ctrl_extreme=100 * np.mean(np.abs(b) > 2)))
    g = pd.DataFrame(rows); g['q_fdr'] = fdr(g.p)
    E = np.abs(Z) > 2; ja, jc = jacc(E[~ctrl]), jacc(E[ctrl])
    lab = ~ctrl; perm = []
    for _ in range(500):
        pl = rng.permutation(lab); perm.append(jacc(E[pl]) - jacc(E[~pl]))
    ctx = g[g.region.str.startswith('vol_ctx')]
    res = dict(dataset=name, site_covariate=site, tiv_covariate=tiv, n_adhd=int(na), n_ctrl=int(nc), n_regions=len(cols),
               n_fdr_sig=int((g.q_fdr < .05).sum()), n_nominal=int((g.p < .05).sum()),
               mean_d_cortical=float(ctx.d.mean()), mean_d_all=float(g.d.mean()),
               max_abs_d=float(g.d.abs().max()), max_abs_d_region=g.loc[g.d.abs().idxmax(), 'region'],
               controls_oos_sd=float(np.nanstd(zc)), controls_frac_gt2=float(np.mean(np.abs(zc) > 2)),
               prop_ge1_extreme_adhd=float(E[~ctrl].any(1).mean()), prop_ge1_extreme_ctrl=float(E[ctrl].any(1).mean()),
               mean_n_extreme_adhd=float(E[~ctrl].sum(1).mean()), mean_n_extreme_ctrl=float(E[ctrl].sum(1).mean()),
               max_pct_adhd_extreme_any_region=float(g.pct_adhd_extreme.max()),
               jaccard_adhd=ja, jaccard_ctrl=jc, jaccard_perm_p=float(np.mean(np.abs(perm) >= abs(ja - jc))),
               min_detectable_d_80pct=float((stats.norm.ppf(.975) + stats.norm.ppf(.8)) * np.sqrt(1 / na + 1 / nc)))
    if 'asrs_score' in d and d.asrs_score.notna().sum() > 20:
        burden = np.nanmean(np.abs(Z), 1); m = d.asrs_score.notna().values
        r, p = stats.spearmanr(burden[m], d.asrs_score.values[m]); res.update(burden_vs_asrs_rho=float(r), burden_vs_asrs_p=float(p), burden_vs_asrs_n=int(m.sum()))
    return g, res

out = {}
for name, site in (('UCLA_CNP_ds000030', True), ('ADHD200', True)):
    d = v[v.dataset == name].reset_index(drop=True)
    for tiv in (False, True):
        g, r = run(name, d, site, tiv)
        tag = f"{'adults' if name.startswith('UCLA') else 'children_synthseg'}_{'tiv' if tiv else 'raw'}"
        g.to_csv(f'group_{tag}.csv', index=False); out[tag] = r

# Does the regional pattern agree across ages / tools? Cortical parcels only.
def ctxd(tag):
    g = pd.read_csv(f'group_{tag}.csv'); g = g[g.region.str.startswith('vol_ctx')]
    g['key'] = g.region.str.replace('vol_ctx_lh_', 'L_').str.replace('vol_ctx_rh_', 'R_'); return g.set_index('key').d
fsc = pd.read_csv('../../analysis/group_comparison.csv').set_index('region').d
fs_area = fsc[fsc.index.str.endswith('_area')]; fs_area.index = fs_area.index.str.replace('_area', '')
a, c = ctxd('adults_raw'), ctxd('children_synthseg_raw'); k = a.index.intersection(c.index).intersection(fs_area.index)
out['pattern_agreement'] = dict(
    adult_vs_child_synthseg_r=float(stats.pearsonr(a[k], c[k])[0]),
    adult_vs_child_freesurfer_area_r=float(stats.pearsonr(a[k], fs_area[k])[0]),
    child_synthseg_vs_child_freesurfer_area_r=float(stats.pearsonr(c[k], fs_area[k])[0]), n_regions=len(k))
json.dump(out, open('results.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
