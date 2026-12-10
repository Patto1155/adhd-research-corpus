"""Normative-modelling heterogeneity analysis, ADHD structural MRI. Run: python3 analysis.py"""
import json, warnings
import numpy as np, pandas as pd
import statsmodels.api as sm
from scipy import stats
from patsy import dmatrix
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.decomposition import PCA
from sklearn.model_selection import KFold
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
OUT = "/home/user/adhd-research-corpus/audit/scans/analysis/"
rng = np.random.default_rng(0)
R = {}

def fdr(p):
    p = np.asarray(p); n = len(p); o = np.argsort(p); q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)

# ---------- 1 QC ----------
d = pd.read_csv("/home/user/scans_raw/merged_long.csv")
R["n_raw"] = len(d)
d = d[d.diagnosis.isin(["ADHD", "control"])]
R["n_after_dx"] = len(d)
feat = [c for c in d.columns if c.endswith("_vol") or c.endswith("_thickness") or c.endswith("_area")] + ["eTIV", "BrainSegVol"]
d = d.dropna(subset=feat + ["age", "sex"])
R["n_after_missing"] = len(d)
nc = d[d.diagnosis == "control"].groupby("site").size()
keep = nc[nc >= 10].index
R["sites_dropped_lt10_controls"] = [s for s in d.site.unique() if s not in keep]
d = d[d.site.isin(keep)].reset_index(drop=True)
d["ageband"] = pd.cut(d.age, [0, 10, 15, 100], right=False, labels=["5-9", "10-14", "15-21"])
d["male"] = (d.sex == "M").astype(int)
d["adhd"] = (d.diagnosis == "ADHD").astype(int)
R["N_final"] = len(d)
R["N_by_site_dx"] = d.groupby(["site", "diagnosis"]).size().unstack(fill_value=0).to_dict("index")
R["N_by_dx_sex"] = d.groupby(["diagnosis", "sex"]).size().unstack(fill_value=0).to_dict("index")
R["N_by_dx_ageband"] = d.groupby(["diagnosis", "ageband"]).size().unstack(fill_value=0).to_dict("index")
R["age_mean_sd_by_dx"] = d.groupby("diagnosis").age.agg(["mean", "std"]).to_dict("index")
R["n_features"] = len(feat)

# ---------- 2 ComBat (own parametric EB implementation; neuroCombat/neuroHarmonize unbuildable here) ----------
def combat(Y, batch, X):
    """Y: n x p, batch: array, X: n x k covariates (to preserve; no intercept). Johnson 2007 parametric EB."""
    Y = Y.T; p, n = Y.shape
    bl = np.unique(batch); B = np.stack([(batch == b).astype(float) for b in bl], 1)
    design = np.hstack([B, X])
    beta = np.linalg.lstsq(design, Y.T, rcond=None)[0]
    nb = B.sum(0) / n
    grand = nb @ beta[:len(bl)]
    resid = Y.T - design @ beta
    var_pooled = (resid ** 2).mean(0)
    stand_mean = np.outer(np.ones(n), grand) + X @ beta[len(bl):]
    Z = (Y.T - stand_mean) / np.sqrt(var_pooled)
    gh, dh = [], []
    for b in bl:
        idx = batch == b; Zb = Z[idx]
        gh.append(Zb.mean(0)); dh.append(Zb.var(0, ddof=1))
    gh, dh = np.array(gh), np.array(dh)
    gbar, t2 = gh.mean(1), gh.var(1, ddof=1)
    def aprior(x): m, s = x.mean(), x.var(ddof=1); return (2 * s + m ** 2) / s
    def bprior(x): m, s = x.mean(), x.var(ddof=1); return (m * s + m ** 3) / s
    Zadj = np.zeros_like(Z)
    for i, b in enumerate(bl):
        idx = batch == b; Zb = Z[idx]; ni = idx.sum()
        a_, b_ = aprior(dh[i]), bprior(dh[i])
        g, dd = gh[i].copy(), dh[i].copy()
        for _ in range(200):
            gn = (ni * t2[i] * gh[i] + dd * gbar[i]) / (ni * t2[i] + dd)
            sum2 = ((Zb - gn) ** 2).sum(0)
            dn = (0.5 * sum2 + b_) / (ni / 2 + a_ - 1)
            if max(np.abs(gn - g).max(), np.abs(dn - dd).max()) < 1e-6: g, dd = gn, dn; break
            g, dd = gn, dn
        Zadj[idx] = (Zb - g) / np.sqrt(dd)
    return (Zadj * np.sqrt(var_pooled) + stand_mean).T if False else (Zadj * np.sqrt(var_pooled) + stand_mean)

def site_r2(Yd):
    """mean partial R2 of site, after age, age^2, sex, dx"""
    base = sm.add_constant(np.column_stack([d.age, d.age ** 2, d.male, d.adhd]))
    sd = pd.get_dummies(d.site, drop_first=True).values.astype(float)
    full = np.hstack([base, sd]); r2 = []
    for j in range(Yd.shape[1]):
        y = Yd[:, j]
        r0 = ((y - base @ np.linalg.lstsq(base, y, rcond=None)[0]) ** 2).sum()
        r1 = ((y - full @ np.linalg.lstsq(full, y, rcond=None)[0]) ** 2).sum()
        r2.append(1 - r1 / r0)
    return np.array(r2)

Y0 = d[feat].values.astype(float)
Xc = np.column_stack([d.age, d.male, d.adhd]).astype(float)
Y1 = combat(Y0, d.site.values, Xc)
r0, r1 = site_r2(Y0), site_r2(Y1)
R["combat"] = {"impl": "own parametric empirical-Bayes ComBat (Johnson 2007); covariates preserved: age(linear), sex, diagnosis; batch=site",
               "mean_site_partial_R2_before": r0.mean(), "mean_site_partial_R2_after": r1.mean(),
               "median_before": np.median(r0), "median_after": np.median(r1)}
H = d.copy(); H[feat] = Y1
d[feat] = Y0  # raw kept in d; harmonised in H

# ---------- 3 Classic group comparison ----------
rows = []
for f in feat:
    isvol = f.endswith("_vol") or f == "BrainSegVol"; isarea = f.endswith("_area")
    cols = [H.adhd, H.age, H.age ** 2, H.male]
    if (isvol or isarea) and f != "eTIV": cols.append(H.eTIV)
    X = sm.add_constant(np.column_stack(cols)); m = sm.OLS(H[f].values, X).fit()
    t = m.tvalues[1]; dfres = m.df_resid
    n1, n0 = H.adhd.sum(), (1 - H.adhd).sum()
    dcoh = m.params[1] / np.sqrt(m.scale)
    se = np.sqrt((n1 + n0) / (n1 * n0) + dcoh ** 2 / (2 * (n1 + n0)))
    rows.append(dict(region=f, d=dcoh, ci_lo=dcoh - 1.96 * se, ci_hi=dcoh + 1.96 * se, p=m.pvalues[1]))
G = pd.DataFrame(rows); G["q_fdr"] = fdr(G.p.values)
# sensitivity: excluding Pittsburgh (no ADHD) irrelevant to within-model; also raw (non-harmonised, site as covariate)
G.to_csv(OUT + "group_comparison.csv", index=False)
G["type"] = np.where(G.region.str.endswith("thickness"), "thickness", np.where(G.region.str.endswith("area"), "area",
                     np.where(G.region.str.startswith("aseg") | G.region.isin(["BrainSegVol"]), "volume", "eTIV")))
sub = G[G.region.str.startswith("aseg") & ~G.region.str.contains("Ventricle|CSF|CC|Vent")]
R["group"] = {"n_tests": len(G), "n_fdr_sig_q05": int((G.q_fdr < .05).sum()),
              "n_nominal_p05": int((G.p < .05).sum()),
              "max_abs_d": G.d.abs().max(), "max_abs_d_region": G.loc[G.d.abs().idxmax(), "region"],
              "mean_d_by_type": G.groupby("type").d.mean().to_dict(), "mean_abs_d_by_type": G.groupby("type").d.apply(lambda x: x.abs().mean()).to_dict(),
              "subcortical_gm_mean_d": sub.d.mean(), "subcortical_gm_mean_abs_d": sub.d.abs().mean(),
              "subcortical_ADHD_smaller_n": int((sub.d < 0).sum()), "subcortical_n": len(sub),
              "top10": G.reindex(G.d.abs().sort_values(ascending=False).index).head(10)[["region", "d", "p", "q_fdr"]].to_dict("records"),
              "eTIV_d": G.loc[G.region == "eTIV", "d"].item(), "BrainSegVol_d": G.loc[G.region == "BrainSegVol", "d"].item(),
              "enigma_note": "ENIGMA-ADHD (Hoogman 2017/2019) subcortical d~-0.1 to -0.2 (children); cortical d~-0.1 to -0.2 (area)."}

# ---------- 4 Normative model ----------
regs = feat  # all regions incl. eTIV, BrainSegVol
def design(age, male, ref=None):
    S = dmatrix("cr(age, df=5) - 1", {"age": age}, return_type="dataframe") if ref is None else ref
    return S
def fit_pred(train, test, f):
    # natural cubic regression spline for age (df=5) + sex, fixed knots from training data
    ds = dmatrix("cr(age, df=5)", {"age": train.age.values}, return_type="dataframe")
    di = ds.design_info
    Xtr = np.column_stack([ds.values, train.male.values])
    Xte = np.column_stack([np.asarray(__import__("patsy").build_design_matrices([di], {"age": np.clip(test.age.values, train.age.min(), train.age.max())})[0]), test.male.values])
    m = sm.OLS(train[f].values, Xtr).fit()
    sd = np.sqrt(m.scale)
    return (test[f].values - Xte @ m.params) / sd
Z = np.full((len(H), len(regs)), np.nan)
ctrl = np.where(H.adhd == 0)[0]; adhd = np.where(H.adhd == 1)[0]
Hc = H.iloc[ctrl]
kf = KFold(10, shuffle=True, random_state=1)
for j, f in enumerate(regs):
    Z[adhd, j] = fit_pred(Hc, H.iloc[adhd], f)
    for tr, te in kf.split(ctrl):
        Z[ctrl[te], j] = fit_pred(Hc.iloc[tr], Hc.iloc[te], f)
Zdf = pd.DataFrame(Z, columns=regs); Zdf.insert(0, "subject", H.subject.values); Zdf.insert(1, "diagnosis", H.diagnosis.values)
Zdf.to_csv(OUT + "zscores.csv", index=False)
zc = Z[ctrl]; zA = Z[adhd]
allc = zc.ravel()
R["calibration_controls_oos"] = {"mean_z": allc.mean(), "sd_z": allc.std(), "skew": stats.skew(allc), "excess_kurtosis": stats.kurtosis(allc),
    "frac_abs_gt2": float((np.abs(allc) > 2).mean()), "expected_frac_gt2_normal": 0.0455,
    "per_region_sd_range": [float(zc.std(0).min()), float(zc.std(0).max())],
    "per_region_mean_range": [float(zc.mean(0).min()), float(zc.mean(0).max())],
    "frac_pos_gt2": float((allc > 2).mean()), "frac_neg_lt_m2": float((allc < -2).mean())}
R["adhd_z_summary"] = {"mean_z": zA.mean(), "sd_z": zA.std(), "frac_abs_gt2": float((np.abs(zA) > 2).mean())}
# site mean z of controls (residual site effects after ComBat)
sm_z = pd.DataFrame(zc).groupby(H.site.values[ctrl]).mean().abs().mean(1)
R["calibration_controls_oos"]["mean_abs_regionmean_z_by_site"] = sm_z.to_dict()

# ---------- 5 Heterogeneity ----------
E = (np.abs(Z) > 2)
cnt = E.sum(1); H["n_ext"] = cnt; H["burden"] = np.abs(Z).sum(1); H["any_ext"] = cnt >= 1
H["n_ext_pos"] = (Z > 2).sum(1); H["n_ext_neg"] = (Z < -2).sum(1)
def grp(mask): return cnt[mask]
ca, cc = cnt[adhd], cnt[ctrl]
tab = np.array([[ (ca >= 1).sum(), (ca < 1).sum()], [(cc >= 1).sum(), (cc < 1).sum()]])
def prop_ci(k, n): return stats.binomtest(int(k), int(n)).proportion_ci(method="wilson")
# site-adjusted tests
mdl = sm.GLM(H.any_ext.astype(int), sm.add_constant(pd.concat([H.adhd, H.age, H.male, pd.get_dummies(H.site, drop_first=True).astype(float)], axis=1).astype(float)), family=sm.families.Binomial()).fit()
mnb = sm.GLM(H.n_ext, sm.add_constant(pd.concat([H.adhd, H.age, H.male, pd.get_dummies(H.site, drop_first=True).astype(float)], axis=1).astype(float)), family=sm.families.NegativeBinomial(alpha=1.0)).fit()
mb = sm.OLS(H.burden.values, sm.add_constant(pd.concat([H.adhd, H.age, H.male, pd.get_dummies(H.site, drop_first=True).astype(float)], axis=1).astype(float))).fit()
R["extreme"] = {"n_regions": len(regs),
    "adhd_prop_ge1": float((ca >= 1).mean()), "adhd_prop_ge1_ci": list(prop_ci((ca >= 1).sum(), len(ca))),
    "ctrl_prop_ge1": float((cc >= 1).mean()), "ctrl_prop_ge1_ci": list(prop_ci((cc >= 1).sum(), len(cc))),
    "fisher_p_ge1": stats.fisher_exact(tab)[1], "fisher_OR": stats.fisher_exact(tab)[0],
    "logit_adjusted_site_age_sex_OR_adhd": float(np.exp(mdl.params["adhd"])), "logit_adjusted_p": float(mdl.pvalues["adhd"]),
    "adhd_mean_count": float(ca.mean()), "ctrl_mean_count": float(cc.mean()),
    "adhd_median_count": float(np.median(ca)), "ctrl_median_count": float(np.median(cc)),
    "mannwhitney_p_count": float(stats.mannwhitneyu(ca, cc).pvalue),
    "negbin_site_adj_rate_ratio_adhd": float(np.exp(mnb.params["adhd"])), "negbin_p": float(mnb.pvalues["adhd"]),
    "adhd_mean_pos_ext": float(H.n_ext_pos[adhd].mean()), "adhd_mean_neg_ext": float(H.n_ext_neg[adhd].mean()),
    "ctrl_mean_pos_ext": float(H.n_ext_pos[ctrl].mean()), "ctrl_mean_neg_ext": float(H.n_ext_neg[ctrl].mean()),
    "adhd_mean_burden": float(H.burden[adhd].mean()), "ctrl_mean_burden": float(H.burden[ctrl].mean()),
    "burden_site_adj_diff": float(mb.params["adhd"]), "burden_site_adj_p": float(mb.pvalues["adhd"]),
    "burden_d_raw": float((H.burden[adhd].mean() - H.burden[ctrl].mean()) / np.sqrt((H.burden[adhd].var() + H.burden[ctrl].var()) / 2)),
    "adhd_max_count": int(ca.max()), "ctrl_max_count": int(cc.max())}
# by site (ADHD vs control where both exist)
bs = {}
for s in H.site.unique():
    a = (H.site == s) & (H.adhd == 1); c = (H.site == s) & (H.adhd == 0)
    if a.sum() >= 5 and c.sum() >= 5:
        bs[s] = dict(n_adhd=int(a.sum()), n_ctrl=int(c.sum()), mean_count_adhd=float(cnt[a].mean()), mean_count_ctrl=float(cnt[c].mean()),
                     prop_ge1_adhd=float((cnt[a] >= 1).mean()), prop_ge1_ctrl=float((cnt[c] >= 1).mean()))
R["extreme_by_site"] = bs
# per-region % extreme
pa = E[adhd].mean(0) * 100; pc = E[ctrl].mean(0) * 100
PR = pd.DataFrame(dict(region=regs, pct_adhd=pa, pct_ctrl=pc, pct_adhd_pos=(zA > 2).mean(0) * 100, pct_adhd_neg=(zA < -2).mean(0) * 100))
PR.to_csv(OUT + "region_extreme_pct.csv", index=False)
top = PR.sort_values("pct_adhd", ascending=False).head(10)
R["spatial"] = {"max_pct_adhd_any_region": float(pa.max()), "max_region_adhd": regs[int(pa.argmax())],
                "max_pct_ctrl_any_region": float(pc.max()), "max_region_ctrl": regs[int(pc.argmax())],
                "mean_pct_adhd": float(pa.mean()), "mean_pct_ctrl": float(pc.mean()),
                "top10_adhd": top.to_dict("records"),
                "n_regions_pct_adhd_gt_10": int((pa > 10).sum())}
# per-region Fisher test
pf = np.array([stats.fisher_exact([[E[adhd, j].sum(), len(adhd) - E[adhd, j].sum()], [E[ctrl, j].sum(), len(ctrl) - E[ctrl, j].sum()]])[1] for j in range(len(regs))])
R["spatial"]["n_regions_fisher_fdr05"] = int((fdr(pf) < .05).sum()); R["spatial"]["min_fisher_p"] = float(pf.min())

# Jaccard overlap permutation
def mean_jacc(Ex):
    Ex = Ex.astype(np.float32); inter = Ex @ Ex.T; s = Ex.sum(1); union = s[:, None] + s[None, :] - inter
    iu = np.triu_indices(len(Ex), 1); u = union[iu]; ok = u > 0
    return (inter[iu][ok] / u[ok]).mean()
has = cnt >= 1
Eh = E[has]; adh = (H.adhd.values[has] == 1); sites = H.site.values[has]
jA, jC = mean_jacc(Eh[adh]), mean_jacc(Eh[~adh]); obs = jA - jC
# also mean pairwise Jaccard computed on all with >=1 extreme region
null = np.empty(5000)
site_idx = [np.where(sites == s)[0] for s in np.unique(sites)]
Ef = Eh.astype(np.float32); s_ = Ef.sum(1)
inter = Ef @ Ef.T; union = s_[:, None] + s_[None, :] - inter; J = inter / union; np.fill_diagonal(J, np.nan)
def mj(ix):
    sub = J[np.ix_(ix, ix)]; return np.nanmean(sub)
for i in range(5000):
    lab = adh.copy()
    for ix in site_idx: lab[ix] = rng.permutation(adh[ix])  # permute within site
    null[i] = mj(np.where(lab)[0]) - mj(np.where(~lab)[0])
R["jaccard"] = {"n_adhd_with_ge1": int(adh.sum()), "n_ctrl_with_ge1": int((~adh).sum()),
                "mean_jaccard_adhd": float(jA), "mean_jaccard_ctrl": float(jC), "diff": float(obs),
                "perm_null_mean": float(null.mean()), "perm_null_sd": float(null.std()),
                "p_two_sided": float((1 + (np.abs(null) >= abs(obs)).sum()) / 5001), "perms": 5000, "permutation_within_site": True}
# Jaccard under independence-ish: random-region control: mean Jaccard for sets of same sizes uniformly placed
exp_j = []
sz = cnt[adhd][cnt[adhd] > 0][:150]
for _ in range(20):
    sets = np.zeros((len(sz), len(regs)), bool)
    for i, k in enumerate(sz): sets[i, rng.choice(len(regs), k, replace=False)] = True
    exp_j.append(mean_jacc(sets))
R["jaccard"]["expected_if_uniform_random_placement_adhd_sizes"] = float(np.mean(exp_j))

# ---------- 6 Continuity ----------
H["scale_key"] = H.site + "|" + H.score_scale.fillna("NA")
for c in ["inattentive_score", "hyperactive_score"]:
    H[c + "_z"] = H.groupby("scale_key")[c].transform(lambda x: (x - x.mean()) / x.std(ddof=1) if x.notna().sum() > 5 else np.nan)
H["symptom_z"] = H[["inattentive_score_z", "hyperactive_score_z"]].mean(axis=1, skipna=False)
H["is_penn"] = H.site == "Penn"
res = {}
def corr(mask, y, name):
    m = mask & H[y].notna().values
    if m.sum() < 10: return
    r, p = stats.spearmanr(H.loc[m, "burden"], H.loc[m, y])
    # site-adjusted partial: residualise both on site dummies + age + sex
    D = sm.add_constant(pd.concat([H.loc[m, ["age", "male"]], pd.get_dummies(H.loc[m, "site"], drop_first=True).astype(float)], axis=1).astype(float))
    rb = sm.OLS(H.loc[m, "burden"].values, D).fit().resid; rs = sm.OLS(H.loc[m, y].values, D).fit().resid
    rp, pp = stats.pearsonr(rb, rs)
    res[name] = dict(n=int(m.sum()), spearman_r=float(r), p=float(p), partial_r_adj_site_age_sex=float(rp), partial_p=float(pp))
A = (H.adhd == 1).values; ALL = np.ones(len(H), bool); NP = ~H.is_penn.values
for y in ["symptom_z", "inattentive_score_z", "hyperactive_score_z"]:
    corr(A, y, f"ADHD_{y}"); corr(ALL, y, f"all_{y}"); corr(A & NP, y, f"ADHD_noPenn_{y}"); corr(ALL & NP, y, f"all_noPenn_{y}")
corr(A, "symptom_z", "ADHD_symptom_z")
for s in ["KKI", "NYU", "OHSU", "Peking", "Penn"]:
    corr(A & (H.site == s).values, "symptom_z", f"ADHD_site_{s}_symptom_z")
for b in ["5-9", "10-14", "15-21"]:
    mb_ = (H.ageband == b).values
    corr(A & mb_, "symptom_z", f"ADHD_age{b}_symptom_z"); corr(ALL & mb_, "symptom_z", f"all_age{b}_symptom_z")
R["continuity_burden_vs_symptom"] = res
# burden by age band & dx
R["burden_by_ageband_dx"] = H.groupby(["ageband", "diagnosis"]).burden.agg(["mean", "count"]).reset_index().to_dict("records")
R["extreme_count_by_ageband_dx"] = H.groupby(["ageband", "diagnosis"]).n_ext.mean().reset_index().to_dict("records")
# difference by age band interaction on burden
Dm = pd.concat([H.adhd, H.age, H.male, (H.adhd * H.age).rename("adhd_x_age"), pd.get_dummies(H.site, drop_first=True).astype(float)], axis=1).astype(float)
mi = sm.OLS(H.burden.values, sm.add_constant(Dm)).fit()
R["burden_adhd_x_age_interaction"] = dict(beta=float(mi.params["adhd_x_age"]), p=float(mi.pvalues["adhd_x_age"]))
# region-level z vs symptom (ADHD, Penn excluded for sign uncertainty, and incl.)
def region_corr(mask, name):
    m = mask & H.symptom_z.notna().values
    rr, pp = [], []
    for j in range(len(regs)):
        r, p = stats.spearmanr(Z[m, j], H.symptom_z[m]); rr.append(r); pp.append(p)
    q = fdr(np.array(pp)); i = int(np.argmin(pp))
    return dict(n=int(m.sum()), n_fdr05=int((q < .05).sum()), min_p=float(min(pp)), min_p_region=regs[i], r_at_min=float(rr[i]), min_q=float(q.min()),
                max_abs_r=float(np.abs(rr).max()))
R["continuity_region_z_vs_symptom"] = {"ADHD_noPenn": region_corr(A & NP, "a"), "all_noPenn": region_corr(ALL & NP, "b"), "ADHD_all_sites": region_corr(A, "c")}

# ---------- 7 Clustering ----------
def cluster_stats(Zm, seed=0, npc=10, kmax=5):
    Zs = np.nan_to_num(Zm)
    P = PCA(min(npc, Zs.shape[0] - 1), random_state=0).fit_transform(Zs)
    sil, bic = {}, {}
    for k in range(2, kmax + 1):
        km = KMeans(k, n_init=10, random_state=seed).fit(P); sil[k] = silhouette_score(P, km.labels_)
        bic[k] = GaussianMixture(k, covariance_type="diag", n_init=3, random_state=seed).fit(P).bic(P)
    bic1 = GaussianMixture(1, covariance_type="diag", random_state=seed).fit(P).bic(P)
    return sil, bic, bic1, P
silA, bicA, bic1A, PA = cluster_stats(zA)
kbest = max(silA, key=silA.get)
# stability: bootstrap ARI at kbest
def stability(P, k, nb=50):
    base = KMeans(k, n_init=10, random_state=0).fit(P).labels_; aris = []
    for b in range(nb):
        ix = rng.choice(len(P), len(P), replace=True)
        km = KMeans(k, n_init=10, random_state=b).fit(P[ix]); aris.append(adjusted_rand_score(base, km.predict(P)))
    return float(np.mean(aris))
stabA = stability(PA, kbest)
# controls: equal-size random subsamples
silC_list, bicC_list = [], []
for r_ in range(20):
    ix = rng.choice(len(zc), len(zA), replace=False)
    s_, b_, b1_, _ = cluster_stats(zc[ix], seed=r_); silC_list.append(max(s_.values())); bicC_list.append(b1_ - min(b_.values()))
# permuted (columns shuffled independently) ADHD
silP_list, bicP_list = [], []
for r_ in range(100):
    Zp = np.column_stack([rng.permutation(zA[:, j]) for j in range(zA.shape[1])])
    s_, b_, b1_, _ = cluster_stats(Zp, seed=r_, kmax=5); silP_list.append(max(s_.values())); bicP_list.append(b1_ - min(b_.values()))
R["clustering"] = {"adhd_silhouette_by_k": silA, "adhd_best_k_silhouette": kbest, "adhd_best_silhouette": silA[kbest],
    "adhd_bic_by_k": bicA, "adhd_bic_k1": bic1A, "adhd_bic_best_k": min(bicA, key=bicA.get), "adhd_bic_gain_vs_1_cluster": float(bic1A - min(bicA.values())),
    "adhd_bootstrap_ARI_at_best_k": stabA,
    "controls_subsample_best_silhouette_mean": float(np.mean(silC_list)), "controls_best_silhouette_sd": float(np.std(silC_list)),
    "controls_bic_gain_mean": float(np.mean(bicC_list)),
    "permuted_best_silhouette_mean": float(np.mean(silP_list)), "permuted_best_silhouette_95pct": float(np.percentile(silP_list, 95)),
    "permuted_bic_gain_mean": float(np.mean(bicP_list)),
    "p_silhouette_vs_permuted": float((1 + (np.array(silP_list) >= silA[kbest]).sum()) / 101),
    "pca_ncomp": 10, "pca_var_explained_adhd": float(PCA(10).fit(np.nan_to_num(zA)).explained_variance_ratio_.sum())}
# does best cluster align with site? (confound check)
kmb = KMeans(kbest, n_init=10, random_state=0).fit(PA).labels_
ct = pd.crosstab(kmb, H.site.values[adhd])
R["clustering"]["cluster_by_site_chi2_p"] = float(stats.chi2_contingency(ct)[1]); R["clustering"]["cluster_sizes"] = np.bincount(kmb).tolist()
R["clustering"]["cluster_by_site"] = ct.to_dict()

# ---------- figures ----------
plt.rcParams.update({"font.size": 9})
o = PR.sort_values("pct_adhd", ascending=False).head(40)
fig, ax = plt.subplots(figsize=(8, 7)); y = np.arange(len(o))[::-1]
ax.barh(y + .2, o.pct_adhd, .4, label="ADHD", color="#c44e52"); ax.barh(y - .2, o.pct_ctrl, .4, label="Control", color="#4c72b0")
ax.set_yticks(y); ax.set_yticklabels(o.region, fontsize=7); ax.set_xlabel("% participants with |z|>2 in region"); ax.axvline(4.55, ls=":", c="k", lw=.8)
ax.set_title("Top 40 regions by extreme-deviation prevalence (dotted = 4.6% null)"); ax.legend(); fig.tight_layout(); fig.savefig(OUT + "fig1_overlap_by_region.png", dpi=130); plt.close()
fig, ax = plt.subplots(figsize=(6, 4)); mx = int(max(ca.max(), cc.max())) + 1; bins = np.arange(0, mx + 2) - .5
ax.hist(cc, bins, alpha=.6, density=True, label=f"Control (n={len(cc)})", color="#4c72b0"); ax.hist(ca, bins, alpha=.6, density=True, label=f"ADHD (n={len(ca)})", color="#c44e52")
ax.set_xlabel("# regions with |z|>2"); ax.set_ylabel("proportion"); ax.legend(); ax.set_title("Extreme-deviation count"); fig.tight_layout(); fig.savefig(OUT + "fig2_extreme_count.png", dpi=130); plt.close()
m = A & H.symptom_z.notna().values
fig, axs = plt.subplots(1, 2, figsize=(9, 4))
for a_, mm, t in [(axs[0], m, "ADHD"), (axs[1], ALL & H.symptom_z.notna().values, "All")]:
    for s in sorted(H.site[mm].unique()): k = mm & (H.site == s).values; a_.scatter(H.symptom_z[k], H.burden[k], s=8, alpha=.6, label=s)
    r_ = stats.spearmanr(H.symptom_z[mm], H.burden[mm]); a_.set_title(f"{t}: Spearman r={r_[0]:.2f}, p={r_[1]:.2g}"); a_.set_xlabel("symptom z (within site/scale)"); a_.set_ylabel("sum |z|")
axs[0].legend(fontsize=6); fig.tight_layout(); fig.savefig(OUT + "fig3_symptom_vs_burden.png", dpi=130); plt.close()
fig, ax = plt.subplots(figsize=(6, 4)); ks = list(silA)
ax.plot(ks, [silA[k] for k in ks], "o-", c="#c44e52", label="ADHD")
ax.axhline(np.mean(silC_list), c="#4c72b0", label="Controls (subsampled)"); ax.axhline(np.percentile(silP_list, 95), c="gray", ls="--", label="Permuted 95th pct (best k)")
ax.set_xlabel("k"); ax.set_ylabel("silhouette"); ax.legend(); fig.tight_layout(); fig.savefig(OUT + "fig4_clustering.png", dpi=130); plt.close()

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating,)): return float(o)
    if isinstance(o, (np.integer,)): return int(o)
    return o
json.dump(clean(R), open(OUT + "results.json", "w"), indent=1)
print(json.dumps(clean(R), indent=1))
