"""Executes PREREGISTRATION.md (ex-Gaussian, separate routes, time-on-task) on HYPERAKTIV CPT-II."""
import json, sys, warnings, numpy as np, pandas as pd
from scipy import stats, optimize
warnings.filterwarnings('ignore')
RAW = sys.argv[1] if len(sys.argv) > 1 else '/home/user/hyperaktiv_raw'
rng = np.random.default_rng(2026)
pi = pd.read_csv(f'{RAW}/patient_info.csv', sep=';')
c = pd.read_csv(f'{RAW}/CPT.csv', sep=';', encoding='utf-8-sig')
T = c[[f'Trial{i}' for i in range(1, 361)]].values; R = c[[f'Response{i}' for i in range(1, 361)]].values

def exg(x):
    x = np.asarray(x, float)
    if len(x) < 50: return (np.nan,) * 3
    m, s, sk = x.mean(), x.std(), stats.skew(x)
    tau0 = max(s * (max(sk, .05) / 2) ** (1 / 3), 5); sig0 = max(np.sqrt(max(s**2 - tau0**2, 25)), 5); mu0 = m - tau0
    nll = lambda p: -stats.exponnorm.logpdf(x, p[2] / p[1], loc=p[0], scale=p[1]).sum() if p[1] > 1 and p[2] > 1 else 1e12
    r = optimize.minimize(nll, [mu0, sig0, tau0], method='Nelder-Mead', options=dict(maxiter=4000, xatol=.01, fatol=.01))
    mu, sig, tau = r.x
    if not r.success or tau < 1 or sig <= 1: return (np.nan,) * 3
    return mu, sig, tau

rows = []
for i, pid in enumerate(c.ID.values):
    t, r = T[i], R[i]; tgt = t != 0; hit = tgt & (r >= 100) & (r <= 2000)
    rec = dict(ID=int(pid), n_trials=int((t >= 0).sum()), n_hits=int(hit.sum()),
               commission_pct=((~tgt) & (r > 0)).sum() / (~tgt).sum() * 100, omission_pct=(tgt & (r == -1)).sum() / tgt.sum() * 100)
    rec['mu'], rec['sigma'], rec['tau'] = exg(r[hit])
    for h, sl in (('h1', slice(0, 180)), ('h2', slice(180, 360))):
        rec[f'tau_{h}'] = exg(r[sl][hit[sl]])[2]
    rows.append(rec)
d = pd.DataFrame(rows).merge(pi[['ID', 'ADHD', 'SEX', 'AGE', 'MED', 'MADRS', 'ASRS']], on='ID')
bad = (d.n_trials < 300) | (d.n_hits < 100)
d.loc[bad, ['mu', 'sigma', 'tau', 'tau_h1', 'tau_h2', 'commission_pct', 'omission_pct']] = np.nan
d['tau_change'] = d.tau_h2 - d.tau_h1
d.to_csv('features_exgauss.csv', index=False)

def g(a, b):
    a, b = np.asarray(a)[~np.isnan(a)], np.asarray(b)[~np.isnan(b)]; na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2)); J = 1 - 3 / (4 * (na + nb) - 9)
    return J * (a.mean() - b.mean()) / sp
def boot(f, A, C, n=5000):
    v = [f(A[rng.integers(0, len(A), len(A))], C[rng.integers(0, len(C), len(C))]) for _ in range(n)]; return np.percentile(v, [2.5, 97.5]).tolist()
def test(df, col):
    A, C = df[df.ADHD == 1][col].dropna().values, df[df.ADHD == 0][col].dropna().values
    return dict(n_adhd=len(A), n_ctrl=len(C), g=g(A, C), ci=boot(g, A, C), p=stats.mannwhitneyu(A, C).pvalue,
                med_adhd=float(np.median(A)), med_ctrl=float(np.median(C)))
def ancova(df, col):
    import numpy.linalg as L
    x = df[[col, 'ADHD', 'SEX', 'AGE', 'MADRS']].dropna(); X = np.column_stack([np.ones(len(x)), x.ADHD, x.SEX, x.AGE, x.MADRS])
    y = x[col].values; b, *_ = L.lstsq(X, y, rcond=None); res = y - X @ b; df_ = len(y) - X.shape[1]
    se = np.sqrt(res @ res / df_ * np.linalg.inv(X.T @ X)[1, 1]); return dict(beta_adhd=b[1], p=2 * stats.t.sf(abs(b[1] / se), df_), n=len(y))

out = {}
for lab, df in (('all', d), ('unmedicated', d[d.MED == 0])):
    o = {k: test(df, k) for k in ('tau', 'sigma', 'mu', 'commission_pct', 'omission_pct', 'tau_change')}
    sub = df.dropna(subset=['tau', 'sigma']); A, C = sub[sub.ADHD == 1], sub[sub.ADHD == 0]
    diff = lambda a, c: g(a[:, 0], c[:, 0]) - g(a[:, 1], c[:, 1])
    o['P2_gtau_minus_gsigma'] = dict(value=diff(A[['tau', 'sigma']].values, C[['tau', 'sigma']].values),
                                     ci=boot(diff, A[['tau', 'sigma']].values, C[['tau', 'sigma']].values))
    out[lab] = o
out['adjusted'] = {k: ancova(d, k) for k in ('tau', 'sigma', 'commission_pct', 'tau_change')}
# P3 separate routes
A = d[(d.ADHD == 1)].dropna(subset=['tau', 'commission_pct']); C = d[d.ADHD == 0]
rho, p = stats.spearmanr(A.tau, A.commission_pct)
bs = [stats.spearmanr(*A[['tau', 'commission_pct']].values[rng.integers(0, len(A), len(A))].T)[0] for _ in range(5000)]
tt, tc = np.nanpercentile(C.tau, 90), np.nanpercentile(C.commission_pct, 90)
et, ec = A.tau > tt, A.commission_pct > tc
pt, pc = et.mean(), ec.mean()
prof = dict(neither=float((~et & ~ec).mean()), tau_only=float((et & ~ec).mean()), commission_only=float((~et & ec).mean()), both=float((et & ec).mean()))
out['P3'] = dict(n=len(A), rho=rho, rho_ci=np.percentile(bs, [2.5, 97.5]).tolist(), p=p, thresholds=dict(tau=tt, commission=tc),
                 observed=prof, expected_if_independent=dict(neither=(1-pt)*(1-pc), tau_only=pt*(1-pc), commission_only=(1-pt)*pc, both=pt*pc),
                 fisher=dict(zip(['OR', 'p'], stats.fisher_exact(pd.crosstab(et, ec).reindex(index=[False, True], columns=[False, True], fill_value=0).values))))
# omission-based profile (exploratory)
eo = A.omission_pct > np.nanpercentile(C.omission_pct, 90)
out['explore_profile_omission'] = dict(neither=float((~eo & ~ec).mean()), omission_only=float((eo & ~ec).mean()), commission_only=float((~eo & ec).mean()), both=float((eo & ec).mean()), rho=stats.spearmanr(A.omission_pct, A.commission_pct)[0])
out['explore_asrs_within_adhd'] = {k: dict(zip(['rho', 'p'], stats.spearmanr(*d[d.ADHD == 1][[k, 'ASRS']].dropna().values.T))) for k in ('tau', 'sigma', 'mu', 'commission_pct')}
ps = [out['all']['tau']['p'], None, p, out['all']['tau_change']['p']]
q = stats.false_discovery_control([x for x in ps if x is not None]); out['bh_q_P1_P3_P4'] = q.tolist()
json.dump(out, open('results.json', 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=lambda x: round(float(x), 3)))
