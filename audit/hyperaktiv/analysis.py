"""Step 3-4: preregistered tests + figures. Run: python3 -I analysis.py"""
import os, json
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests
import statsmodels.formula.api as smf

D = os.path.dirname(os.path.abspath(__file__)); RAW = "/home/user/hyperaktiv_raw"
rng = np.random.default_rng(20261210); NB = 10000
pi = pd.read_csv(f"{RAW}/patient_info.csv", sep=";")
df = pi.merge(pd.read_csv(f"{D}/features_actigraphy.csv"), on="ID", how="left") \
       .merge(pd.read_csv(f"{D}/features_cpt.csv"), on="ID", how="left") \
       .merge(pd.read_csv(f"{D}/features_hr.csv"), on="ID", how="left")
df["grp"] = df.ADHD.map({1: "ADHD", 0: "Control"})
df["unmed"] = df.MED == 0
Phi = stats.norm.cdf
def overlap(g): return 2 * Phi(-abs(g) / 2) * 100

def hedges(a, b):
    n1, n2 = len(a), len(b)
    sp = np.sqrt(((n1 - 1) * np.var(a, ddof=1) + (n2 - 1) * np.var(b, ddof=1)) / (n1 + n2 - 2))
    return (np.mean(a) - np.mean(b)) / sp * (1 - 3 / (4 * (n1 + n2) - 9))

def group_test(x, label, pred, data=df, family="secondary", note=""):
    d = data[["grp", x]].dropna()
    a = d[d.grp == "ADHD"][x].values; b = d[d.grp == "Control"][x].values
    if len(a) < 5 or len(b) < 5: return None
    g = hedges(a, b)
    bs = [hedges(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(NB)]
    ci = np.percentile(bs, [2.5, 97.5])
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    t = stats.ttest_ind(a, b, equal_var=False)
    return dict(test=label, var=x, family=family, type="group", n_adhd=len(a), n_ctrl=len(b),
                mean_adhd=a.mean(), sd_adhd=a.std(ddof=1), mean_ctrl=b.mean(), sd_ctrl=b.std(ddof=1),
                median_adhd=np.median(a), median_ctrl=np.median(b),
                g=g, ci_lo=ci[0], ci_hi=ci[1], p_mwu=u.pvalue, p_welch=t.pvalue, pred=pred,
                sign_ok=(np.sign(g) == (1 if pred == "+" else -1)), overlap_pct=overlap(g), note=note)

def corr_test(x, y, label, pred, data, family="secondary", sub="ADHD"):
    d = data[data.grp == sub][[x, y]].dropna() if sub else data[[x, y]].dropna()
    n = len(d)
    if n < 8: return None
    r, p = stats.spearmanr(d[x], d[y])
    bs = []
    for _ in range(NB):
        i = rng.integers(0, n, n); rr = stats.spearmanr(d[x].values[i], d[y].values[i])[0]
        if not np.isnan(rr): bs.append(rr)
    ci = np.percentile(bs, [2.5, 97.5])
    return dict(test=label, var=f"{x} ~ {y}", family=family, type=f"spearman_{sub}", n_adhd=n if sub == "ADHD" else np.nan,
                n_ctrl=n if sub == "Control" else np.nan, g=r, ci_lo=ci[0], ci_hi=ci[1], p_mwu=p, p_welch=np.nan,
                pred=pred, sign_ok=(np.sign(r) == (1 if pred == "+" else -1)), overlap_pct=np.nan, note="effect column = Spearman rho")

res = []
# ---------- primaries ----------
P = [group_test("mid_sd", "P1 sleep-midpoint SD (h)", "+", family="primary"),
     group_test("IS", "P2 interdaily stability", "-", family="primary"),
     corr_test("mid_sd", "rt_sd", "P3 midpoint SD ~ CPT RT SD (ADHD)", "+", df, "primary"),
     corr_test("rest_hr", "rt_sd", "P4 resting HR ~ CPT RT SD (ADHD)", "-", df, "primary")]
q = multipletests([p["p_mwu"] for p in P], method="fdr_bh")[1]
for p, qq in zip(P, q): p["q_fdr"] = qq
res += P
# ---------- secondaries ----------
S = []
for x, lab, pred in [("mid_mean", "S mean sleep midpoint", "+"), ("onset_mean", "S mean sleep onset", "+"), ("tst", "S TST (h)", "-"),
                     ("se", "S sleep efficiency", "-"), ("waso", "S WASO (min)", "+"), ("sri", "S Sleep Regularity Index", "-"),
                     ("IV", "S IV", "+"), ("RA", "S RA", "-"), ("L5_onset_h", "S L5 onset", "+"), ("M10_onset_h", "S M10 onset", "+"),
                     ("M10", "S M10 amplitude", "-"), ("rest_hr", "S resting HR", "-"), ("rmssd_med", "S median RMSSD", "+"),
                     ("rt_sd", "S CPT RT SD", "+"), ("rt_cv", "S CPT RT CV", "+"), ("omission_pct", "S omission %", "+"),
                     ("commission_pct", "S commission %", "+"), ("vig_decrement", "S vigilance decrement (SD b6-b1)", "+"),
                     ("mid_mean_thr", "S mean midpoint (threshold scoring)", "+"), ("mid_sd_thr", "S midpoint SD (threshold scoring)", "+"),
                     ("sri_thr", "S SRI (threshold scoring)", "-")]:
    S.append(group_test(x, lab, pred))
for x, y, lab, pred in [("mid_mean", "rt_sd", "S midpoint mean ~ RT SD", "+"), ("mid_sd", "omission_pct", "S midpoint SD ~ omission %", "+"),
                        ("sri", "rt_sd", "S SRI ~ RT SD", "-"), ("IS", "rt_sd", "S IS ~ RT SD", "-"), ("IV", "rt_sd", "S IV ~ RT SD", "+"),
                        ("RA", "rt_sd", "S RA ~ RT SD", "-"), ("rest_hr", "omission_pct", "S resting HR ~ omission %", "-"),
                        ("rmssd_med", "rt_sd", "S RMSSD ~ RT SD", "+"), ("rmssd_med", "omission_pct", "S RMSSD ~ omission %", "+"),
                        ("mid_sd_thr", "rt_sd", "S midpoint SD (thr) ~ RT SD", "+")]:
    S.append(corr_test(x, y, lab, pred, df))
# control-group correlations for comparison + Fisher-z difference for P3/P4
extra = {}
for x, y, name in [("mid_sd", "rt_sd", "P3"), ("rest_hr", "rt_sd", "P4")]:
    rc = corr_test(x, y, f"{name} in controls", "n/a", df, "descriptive", sub="Control")
    ra = [r for r in res if r["test"].startswith(name)][0]
    if rc:
        z = (np.arctanh(ra["g"]) - np.arctanh(rc["g"])) / np.sqrt(1 / (ra["n_adhd"] - 3) + 1 / (rc["n_ctrl"] - 3))
        rc["note"] = f"rho in controls; Fisher-z diff ADHD-ctrl z={z:.2f}, p={2*(1-Phi(abs(z))):.3f}"
        res.append(rc)
# subgroup test H06
v = df.dropna(subset=["mid_mean", "mid_sd"]).copy()
cut_m = v.mid_mean.quantile(.75); cut_s = v.mid_sd.quantile(.75)
v["flag"] = (v.mid_mean > cut_m) | (v.mid_sd > cut_s)
tab = pd.crosstab(v.grp, v.flag).reindex(index=["ADHD", "Control"], columns=[False, True], fill_value=0)
orr, pf = stats.fisher_exact(tab.values, alternative="greater")  # rows ADHD/Control, cols F/T -> need OR of flagged for ADHD
a_f, a_n = tab.loc["ADHD", True], tab.loc["ADHD", False]; c_f, c_n = tab.loc["Control", True], tab.loc["Control", False]
OR = ((a_f + .5) * (c_n + .5)) / ((a_n + .5) * (c_f + .5))
_, pf = stats.fisher_exact([[a_f, a_n], [c_f, c_n]], alternative="greater")
bo = []
na, nc = a_f + a_n, c_f + c_n
for _ in range(NB):
    x1 = rng.binomial(na, a_f / na); x2 = rng.binomial(nc, c_f / nc)
    bo.append(np.log(((x1 + .5) * (nc - x2 + .5)) / ((na - x1 + .5) * (x2 + .5))))
oci = np.exp(np.percentile(bo, [2.5, 97.5]))
sub = dict(test="S H06 subgroup: delayed/irregular flag", var="flag", family="secondary", type="fisher", n_adhd=na, n_ctrl=nc,
           mean_adhd=a_f / na, mean_ctrl=c_f / nc, g=OR, ci_lo=oci[0], ci_hi=oci[1], p_mwu=pf, p_welch=np.nan, pred="+",
           sign_ok=OR > 1, overlap_pct=np.nan, note=f"effect column = odds ratio (Haldane); cut-offs pooled P75: midpoint {cut_m:.2f} h, SD {cut_s:.2f} h; flagged ADHD {a_f}/{na}, control {c_f}/{nc}")
S.append(sub)
# within-ADHD flagged vs non-flagged RT SD
vv = v[(v.grp == "ADHD")].dropna(subset=["rt_sd"])
if vv.flag.sum() >= 3 and (~vv.flag).sum() >= 3:
    a = vv[vv.flag].rt_sd.values; b = vv[~vv.flag].rt_sd.values
    g = hedges(a, b); bs = [hedges(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(NB)]
    S.append(dict(test="S within ADHD: flagged vs non-flagged RT SD", var="rt_sd", family="secondary", type="group", n_adhd=len(a), n_ctrl=len(b),
                  mean_adhd=a.mean(), mean_ctrl=b.mean(), g=g, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                  p_mwu=stats.mannwhitneyu(a, b).pvalue, p_welch=stats.ttest_ind(a, b, equal_var=False).pvalue, pred="+",
                  sign_ok=g > 0, overlap_pct=overlap(g), note="n_adhd = flagged, n_ctrl = non-flagged (both within ADHD)"))
# variance heterogeneity
for x in ["mid_mean", "mid_sd"]:
    d = df[["grp", x]].dropna(); a = d[d.grp == "ADHD"][x]; b = d[d.grp == "Control"][x]
    bf = stats.levene(a, b, center="median")
    S.append(dict(test=f"S Brown-Forsythe spread {x}", var=x, family="secondary", type="variance", n_adhd=len(a), n_ctrl=len(b),
                  mean_adhd=a.std(ddof=1), mean_ctrl=b.std(ddof=1), g=np.nan, p_mwu=bf.pvalue, p_welch=np.nan, pred="+",
                  sign_ok=a.std(ddof=1) > b.std(ddof=1), note="mean columns = SD; ADHD more spread predicted"))
S = [s for s in S if s]
qs = multipletests([s["p_mwu"] for s in S], method="fdr_bh")[1]
for s, qq in zip(S, qs): s["q_fdr"] = qq
res += S
# ---------- sensitivity ----------
sens = []
um = df[df.unmed]
for p in P[:2]:
    r = group_test(p["var"], p["test"] + " [unmedicated only]", p["pred"], data=um, family="sensitivity"); sens.append(r)
for x, y, lab, pred in [("mid_sd", "rt_sd", "P3 unmedicated", "+"), ("rest_hr", "rt_sd", "P4 unmedicated", "-")]:
    sens.append(corr_test(x, y, lab, pred, um, "sensitivity"))
for x in ["mid_sd", "IS"]:
    d = df.dropna(subset=[x, "AGE", "SEX", "MADRS"]).copy()
    m = smf.ols(f"{x} ~ ADHD + C(AGE) + SEX + MADRS", d).fit()
    sd = d[x].std(ddof=1)
    sens.append(dict(test=f"{x} ADHD effect adjusted (age band, sex, MADRS)", var=x, family="sensitivity", type="ols_adj",
                     n_adhd=int((d.ADHD == 1).sum()), n_ctrl=int((d.ADHD == 0).sum()), g=m.params["ADHD"] / sd,
                     ci_lo=m.conf_int().loc["ADHD", 0] / sd, ci_hi=m.conf_int().loc["ADHD", 1] / sd, p_mwu=m.pvalues["ADHD"],
                     p_welch=np.nan, pred="+" if x == "mid_sd" else "-", sign_ok=np.nan, overlap_pct=np.nan,
                     note="effect = OLS ADHD coefficient / pooled SD of outcome (not Hedges g); p = OLS"))
for x, y, lab, pred in [("mid_sd", "rt_sd", "P3 partial (age,sex,MADRS)", "+"), ("rest_hr", "rt_sd", "P4 partial (age,sex,MADRS)", "-")]:
    d = df[(df.grp == "ADHD")].dropna(subset=[x, y, "AGE", "SEX", "MADRS"])
    rx = smf.ols(f"rank_{x} ~ C(AGE)+SEX+MADRS", d.assign(**{f"rank_{x}": d[x].rank()})).fit().resid
    ry = smf.ols(f"rank_{y} ~ C(AGE)+SEX+MADRS", d.assign(**{f"rank_{y}": d[y].rank()})).fit().resid
    r, p = stats.pearsonr(rx, ry)
    sens.append(dict(test=lab, var=f"{x} ~ {y}", family="sensitivity", type="partial_spearman_ADHD", n_adhd=len(d), g=r,
                     ci_lo=np.tanh(np.arctanh(r) - 1.96 / np.sqrt(len(d) - 6)), ci_hi=np.tanh(np.arctanh(r) + 1.96 / np.sqrt(len(d) - 6)),
                     p_mwu=p, pred=pred, sign_ok=np.sign(r) == (1 if pred == "+" else -1), note="partial Spearman via rank residuals; Fisher-z CI approx"))
res += [s for s in sens if s]
R = pd.DataFrame(res)
R.to_csv(f"{D}/results.csv", index=False)

# ---------- descriptives / missingness ----------
desc = []
for g_, d in df.groupby("grp"):
    desc.append(dict(group=g_, N=len(d), female_pct=(d.SEX == 1).mean() * 100, age_band_counts=d.AGE.value_counts().sort_index().to_dict(),
                     acc_avail=int((d.ACC == 1).sum()), act_valid_rhythm=int(d.IS.notna().sum()), act_valid_sleep=int(d.mid_sd.notna().sum()),
                     hr_valid=int(d.rest_hr.notna().sum()), cpt_valid=int(d.rt_sd.notna().sum()),
                     MED1=int((d.MED == 1).sum()), MED9=int((d.MED == 9).sum()), MED0=int((d.MED == 0).sum()), stimulants=int(d.MED_Stimulants.notna().sum()),
                     madrs_mean=d.MADRS.mean(), asrs_mean=d.ASRS.mean(), wurs_mean=d.WURS.mean(), hads_a=d.HADS_A.mean(), hads_d=d.HADS_D.mean(),
                     bipolar=int((d.BIPOLAR == 1).sum()), unipolar=int((d.UNIPOLAR == 1).sum()), anxiety=int((d.ANXIETY == 1).sum()),
                     MED_Sleep=int(d.MED_Sleep.notna().sum()), MED_Antidepr=int(d.MED_Antidepr.notna().sum())))
json.dump(desc, open(f"{D}/descriptives.json", "w"), indent=1, default=str)
# missing for questionnaires
miss = df.groupby("grp")[["WURS", "ASRS", "MADRS", "HADS_A", "HADS_D"]].apply(lambda d: d.isna().sum()).to_dict("index")
json.dump(miss, open(f"{D}/questionnaire_missing.json", "w"), indent=1)
df.to_csv(f"{D}/merged_features.csv", index=False)

# ---------- power ----------
def mdd(n1, n2, alpha=.05, pw=.8):
    from statsmodels.stats.power import TTestIndPower
    return TTestIndPower().solve_power(effect_size=None, nobs1=n1, ratio=n2 / n1, alpha=alpha, power=pw)
def mdr(n, alpha=.05, pw=.8):
    z = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(pw); return np.tanh(z / np.sqrt(n - 3))
pw = {}
for key, x in [("P1_midSD", "mid_sd"), ("P2_IS", "IS")]:
    d = df.dropna(subset=[x]); n1 = (d.ADHD == 1).sum(); n2 = (d.ADHD == 0).sum()
    pw[key] = dict(n_adhd=int(n1), n_ctrl=int(n2), mdd_alpha05=mdd(n1, n2), mdd_alpha0125=mdd(n1, n2, .0125))
for key, (x, y) in [("P3", ("mid_sd", "rt_sd")), ("P4", ("rest_hr", "rt_sd"))]:
    n = len(df[(df.ADHD == 1)][[x, y]].dropna()); pw[key] = dict(n=int(n), mdr_alpha05=mdr(n), mdr_alpha0125=mdr(n, .0125))
json.dump(pw, open(f"{D}/power.json", "w"), indent=1)

# ---------- figures ----------
C = {"ADHD": "#c0392b", "Control": "#2c6fbb"}
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for a_, x, lab in [(ax[0], "mid_mean", "Mean sleep midpoint (clock hour, >24 = after midnight)"), (ax[1], "mid_sd", "SD of nightly sleep midpoint (h)")]:
    d = df.dropna(subset=[x])
    bins = np.linspace(d[x].min(), d[x].max(), 14)
    for g_ in ["ADHD", "Control"]:
        dd = d[d.grp == g_][x]; a_.hist(dd, bins=bins, alpha=.55, color=C[g_], label=f"{g_} (n={len(dd)}, median {dd.median():.2f})")
    a_.set_xlabel(lab); a_.set_ylabel("participants"); a_.legend(frameon=False, fontsize=8)
fig.suptitle("HYPERAKTIV: sleep timing by group (Cole-Kripke, actigraphy)"); fig.tight_layout(); fig.savefig(f"{D}/fig1_sleep_midpoint.png", dpi=150); plt.close(fig)

prof = np.load(f"{D}/profiles.npy", allow_pickle=True).item()
fig, ax = plt.subplots(figsize=(8, 4))
for g_ in ["ADHD", "Control"]:
    ids = df[(df.grp == g_) & df.ID.isin(prof.keys())].ID
    M = np.array([pd.Series(prof[i]).rolling(30, center=True, min_periods=1).mean().values for i in ids])
    m = M.mean(0); se = M.std(0, ddof=1) / np.sqrt(len(M))
    ax.plot(np.arange(1440) / 60, m, color=C[g_], label=f"{g_} (n={len(M)})"); ax.fill_between(np.arange(1440) / 60, m - se, m + se, color=C[g_], alpha=.2)
ax.set_xlabel("clock hour"); ax.set_ylabel("mean activity counts/min (30-min smoothed)"); ax.set_xlim(0, 24); ax.legend(frameon=False)
ax.set_title("Mean 24-h activity profile (mean +/- SE of participant profiles)"); fig.tight_layout(); fig.savefig(f"{D}/fig2_activity_profile.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for a_, x, lab in [(ax[0], "mid_sd", "SD of sleep midpoint (h)"), (ax[1], "rest_hr", "Resting HR (10th pct of 5-min windows, bpm)")]:
    for g_ in ["ADHD", "Control"]:
        d = df[df.grp == g_].dropna(subset=[x, "rt_sd"]); a_.scatter(d[x], d.rt_sd, color=C[g_], alpha=.7, label=f"{g_} (n={len(d)}, rho={stats.spearmanr(d[x], d.rt_sd)[0]:.2f})")
    a_.set_xlabel(lab); a_.set_ylabel("CPT-II RT SD (ms)"); a_.legend(frameon=False, fontsize=8)
fig.suptitle("Primary correlations P3 (left) and P4 (right): ADHD is the preregistered group"); fig.tight_layout(); fig.savefig(f"{D}/fig3_scatter_irregularity_rtsd.png", dpi=150); plt.close(fig)
pd.set_option("display.width", 250)
print(R[["test", "type", "n_adhd", "n_ctrl", "g", "ci_lo", "ci_hi", "p_mwu", "q_fdr", "sign_ok", "overlap_pct"]].round(3).to_string())
print(json.dumps(pw, indent=1)); print(json.dumps(desc, indent=1, default=str))
