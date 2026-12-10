# Normative-modelling heterogeneity analysis, ADHD structural MRI

Code: `analysis.py` (single script). Numbers: `results.json`. Tables: `group_comparison.csv`, `zscores.csv`, `region_extreme_pct.csv`. Figures: `fig1`-`fig4`.

## Methods
- **Data**: `/home/user/scans_raw/merged_long.csv` (ADHD-200 FS 5.3 + Penn LEAD ses-1). Kept ADHD/control only (813 -> 745), dropped rows with any missing region/age/sex (-> 740). No site had <10 controls. 171 features: 19 subcortical GM volumes + ventricles/CSF/brainstem/CC volumes, BrainSegVol, eTIV, 68 thickness, 68 area.
- **Harmonisation**: no ComBat package could be built here (neuroHarmonize needs neuroCombat, which fails to build). I implemented parametric empirical-Bayes ComBat (Johnson 2007) myself; batch = site; age (linear), sex and diagnosis preserved. Not validated against the reference implementation.
- **Group comparison**: OLS on harmonised data, region ~ diagnosis + age + age^2 + sex (+ eTIV for volumes and area). d = beta / residual SD. BH-FDR over 171 tests.
- **Normative model**: controls only, OLS with natural cubic spline of age (df=5) + sex; z = residual / training-fold residual SD. Controls scored by 10-fold CV (out-of-sample); ADHD scored with the model fitted on all controls. No eTIV covariate, so volume/area z-scores include head-size deviation. Homoscedastic residuals assumed.
- **Heterogeneity**: extreme = |z|>2 (171 regions). Jaccard overlap: mean pairwise Jaccard of binary extreme maps among participants with >=1 extreme region; group label permuted 5000 times within site.
- **Continuity**: burden = sum|z|. Symptom scores z-scored within site x scale code, then mean of inattentive and hyperactive z. Spearman, plus partial correlation adjusted for site, age, sex.
- **Clustering**: PCA (10 comps, 56% variance in ADHD), k-means k=2-5 (silhouette), diagonal GMM BIC; compared with 20 equal-size control subsamples and 100 column-permuted ADHD matrices; bootstrap ARI for stability.

## Results
**QC**: final N=740 (281 ADHD, 459 control). Site (ADHD/control): KKI 22/61, NYU 117/95, NeuroIMAGE 25/23, OHSU 42/69, Peking 48/88, Penn 27/34, Pittsburgh 0/89. Sex: ADHD 202M/79F; control 210M/249F. Age band 5-9/10-14/15-21: ADHD 119/127/35; control 153/220/86.

**ComBat**: mean partial R2 of site (after age, sex, dx) 0.130 -> 0.002.

**Group comparison**: 32/171 FDR q<0.05 (57 nominal). Effects are mostly lower in ADHD and largest for cortical surface area (mean d -0.18; max R rostral middle frontal area d=-0.39, q=2e-4; medial/lateral orbitofrontal, pars opercularis, superior frontal also ~ -0.3). Thickness mean d -0.04. Subcortical GM mean d -0.064 (18/19 negative; largest R caudate -0.13, R hippocampus -0.12, none significant after FDR). eTIV d=-0.24 and BrainSegVol d=-0.26. Subcortical effects are in the direction of ENIGMA but about half to a third of its magnitude (d ~ -0.1 to -0.2); cortical area effects are somewhat larger than ENIGMA-ADHD, plausibly inflated by site/sample heterogeneity or by the area-given-eTIV adjustment with ADHD smaller eTIV.

**Calibration** (controls, out-of-sample): mean z 0.001, SD 1.010, excess kurtosis 0.85, 4.76% beyond |2| (normal expectation 4.55%). Per-region SD 1.00-1.03. Residual site offsets in control mean z are small (mean |z| per site 0.04-0.13; NeuroIMAGE largest, n=23).

**Heterogeneity**: with 171 regions nearly everyone has >=1 extreme region (ADHD 96.4%, control 96.1%; Fisher p=0.85; site/age/sex-adjusted OR 0.90, p=0.82), so this metric is uninformative. Mean count: ADHD 10.3 vs control 8.1 (median 6 vs 5; Mann-Whitney p=0.075; site-adjusted negative-binomial rate ratio 1.20, p=0.037). Burden sum|z|: 144.3 vs 135.3 (site-adjusted diff +8.2, p=0.010). Excess in ADHD is negative deviations (6.8 vs 3.7 mean negative extremes). The difference is carried by ages 5-9 (13.1 vs 8.6 extremes) and absent/reversed at 15-21 (6.3 vs 8.4); ADHD x age interaction on burden p=0.014. By site, ADHD > control in OHSU, KKI, Peking, Penn; none in NYU, NeuroIMAGE.
Spatial: maximum regional prevalence in ADHD is 12.1% (R fusiform thickness; controls 5.9% there), then L fusiform, middle temporal, supramarginal, orbitofrontal thickness, and frontal area (~9-10%). No region exceeds 12%, i.e. there is no common region deviating in most patients. Mean per-region prevalence 6.0% vs 4.8%.
Jaccard: mean pairwise overlap within ADHD 0.0228 vs controls 0.0186 (diff 0.0042, within-site permutation p=0.0038, 5000 perms). Overlap is very low in absolute terms (about 2%), slightly above what random placement of same-sized sets would give (0.019), so ADHD maps are marginally more similar to one another than control maps but remain highly idiosyncratic.

**Continuity**: burden vs symptom z in ADHD: Spearman r=0.095 (n=245, p=0.14; partial r=0.075, p=0.24); in all participants r=0.12 (n=548, p=0.005; partial r=0.09, p=0.035). Excluding Penn (ESWAN direction unverified): ADHD r=0.11 (p=0.11); all r=0.12 (p=0.008). Per age band, ADHD: 5-9 r=0.06, 10-14 r=0.11, 15-21 r=-0.10 (n=17); all: 0.15, 0.12, -0.17 (n=41). Region-wise z vs symptoms: 0 regions FDR-significant in ADHD; 34 in all noPenn (strongest L rostral middle frontal area, r=-0.21), which mostly reflects the case-control contrast.

**Clustering**: ADHD best k=2 (silhouette 0.234; BIC also favours 2, gain 53 over 1 cluster; bootstrap ARI 0.73; clusters 176/105; not associated with site, p=0.33). This beats column-permuted data (silhouette 0.076, 95th pct 0.079; p=0.01) but controls give an equal-size silhouette of 0.217 +/- 0.006 and BIC gain 26, i.e. similar structure. The structure is therefore the normal correlation structure of the regions (probably a global size/area axis), not an ADHD-specific subtype. Silhouette 0.23 is weak. No evidence of ADHD-specific stable clusters.

## Limitations
- Site is heavily confounded with diagnosis ratio and scanner (Pittsburgh has no ADHD; NYU holds 42% of ADHD). Custom ComBat unvalidated; the normative model is fitted on harmonised data with diagnosis preserved.
- ADHD-200 FS 5.3 (2011-era child data, no FreeSurfer QC filtering) vs Penn newer FS; motion artefacts in children can mimic thinning and inflate extremes, and could drive both the age-5-9 excess and the negative-deviation excess.
- Only 35 ADHD aged 15-21, no adults; age-band conclusions at 15-21 are weak.
- Symptom measures differ per site (ADHD-200 measure codes unverified; Penn ESWAN direction unverified); NeuroIMAGE and Pittsburgh have none. Within-site z-scoring removes scale but not construct differences.
- 171 correlated regions make "any extreme" saturate; count-based metrics depend on region set. Normative model has no eTIV term and assumes homoscedastic residuals; the ADHD sample is also not independent of the controls through ComBat.
- Cross-sectional, ADHD subtypes and medication not analysed. Results are exploratory (grade Limited).
