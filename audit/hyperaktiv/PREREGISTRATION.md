# PREREGISTRATION - HYPERAKTIV analysis of H06 and H07

Written 2026-12-10 BEFORE any group-wise outcome was computed. This file is frozen once written; its SHA-256 is stored in `PREREGISTRATION.sha256`. Any change of plan is reported only in the DEVIATIONS section of REPORT.md.

## 0. Pre-analysis disclosure (what was seen before this was written)
- Downloaded all files from OSF project 3agwr (CC-BY 4.0 on OSF; README terms: open for research/education, competitions and commercial use need written permission).
- Looked at: file listing and shapes; pooled (not by group) summaries of `patient_info.csv` (coding of columns, counts of MED, AGE bands, ACC/HRV/CPT availability); pooled trial-code frequencies in the CPT file (used only to decode which stimulus code is the non-target, see 4.3); the first rows of one activity file and one HR file. No group-wise comparison of any outcome was run. The dataset paper (ACM MMSys 2021) could not be read in full (publisher blocks automated access); the README and OSF wiki were read. Device model, age-band labels and CPT column coding are therefore not verified from the paper.
- Control group: per the README/OSF wiki, "52 clinical controls" (psychiatric patients without ADHD, not healthy controls). The README notes that the paper's baseline experiments added 31 healthy controls from another dataset (Psykose); those are NOT in the OSF files and NOT used here.

## 1. Hypotheses and predicted directions (from audit/theory/hypotheses.json)
H06 (sleep/body-clock route in a subset): in a subset of people delayed body clock and short or broken sleep amplify ADHD symptoms; people with a delayed body clock show the most variable daytime attention.
Predictions tested here:
- H06-a: ADHD has later and/or more irregular sleep timing and a weaker/more fragmented rest-activity rhythm than clinical controls (later midpoint, higher night-to-night midpoint SD, lower IS, higher IV, lower RA).
- H06-b: because the claim is about a subset, a "delayed/irregular" cluster is over-represented in ADHD (OR > 1) and ADHD shows larger spread (variance) on sleep timing.
- H06-c: within ADHD, more irregular/later sleep goes with more variable attention (higher CPT-II RT SD, more omissions).

H07 (arousal/state regulation in a subset): under-arousal and poor state regulation contribute in some people, mainly in slow, low-demand settings. Benefit/performance should be tied to low baseline arousal.
Predictions tested here:
- H07-a: within ADHD, lower physiological arousal (lower resting HR; higher RMSSD) goes with higher RT variability on the slow, monotonous CPT-II (negative HR-RT SD correlation).
- H07-b: ADHD has lower resting HR / lower daytime activity amplitude than controls; time-on-task RT variability increases more in ADHD.

## 2. Groups, data and exclusions
- Groups: ADHD = `ADHD==1` (n=51), clinical control = `ADHD==0` (n=52).
- Actigraphy: wrist activity counts, 1-min epochs, per-participant files `act/patient_activity_<ID>.csv` (85 participants with ACC==1). HR: RR-interval files `hrv/patient_hr_<ID>.csv` (80 participants with HRV==1). CPT-II: `CPT.csv` (99 participants).
- Exclusions (applied before testing): actigraphy - fewer than 5 complete calendar days with >=80% valid epochs, or fewer than 3 valid nights; HR - fewer than 12 valid 5-min windows; CPT - fewer than 300 of 360 trials recorded, or fewer than 100 valid hits. Participants excluded are listed in the report with reason.
- Missing data: complete-case per test; N per test reported. No imputation.
- Medication (MED: 0 = none, 1 = on psychiatric medication, 9 = unknown/not recorded in file): main analyses include everyone. Sensitivity analysis excludes MED==1 and MED==9 ("unmedicated only"). A second sensitivity analysis adjusts for sex, age band and MADRS (ANCOVA/partial Spearman) because controls are psychiatric patients.

## 3. Primary outcomes (4; Benjamini-Hochberg FDR across these four, q<0.05)
- P1: SD (hours) across nights of sleep-period midpoint, ADHD vs clinical control. Predicted ADHD > control. Test: Mann-Whitney U two-sided; effect size Hedges g (ADHD minus control).
- P2: Interdaily stability (IS) of the rest-activity rhythm, ADHD vs control. Predicted ADHD < control. Same test.
- P3: Within ADHD, Spearman rho between sleep-midpoint SD (P1 variable) and CPT-II RT variability (within-person SD of valid hit RTs). Predicted rho > 0.
- P4: Within ADHD, Spearman rho between resting HR (see 4.4) and CPT-II RT SD. Predicted rho < 0 (lower arousal, more variable).
Primary p values are two-sided; "prediction held" requires correct sign AND BH q<0.05. Correct sign but q>=0.05 is reported as "direction only, not significant".

## 4. Feature definitions (fixed)
4.1 Actigraphy preprocessing. Non-wear: zero-count runs >=120 min whose midpoint falls 09:00-21:00 are set missing. Analysis window: complete calendar days (00:00-24:00) from the first midnight; days with <80% valid epochs dropped.
4.2 Sleep scoring and sleep period. Cole-Kripke (1992) 1-min algorithm, D = 0.001*(106 A[-4] + 54 A[-3] + 58 A[-2] + 76 A[-1] + 230 A[0] + 74 A[+1] + 67 A[+2]); sleep if D<1 (counts uncapped; device scaling unverified, so a sensitivity analysis uses a simple threshold rule: epoch = sleep if 5-min centred rolling mean count < 40... fixed constant 40). Main sleep period per night: within 18:00 day d to 12:00 day d+1, merge sleep bouts separated by <=60 min wake, take the longest merged period; require >=180 min. Onset = first epoch, offset = last epoch, midpoint = (onset+offset)/2 expressed in hours from 18:00 (linear scale, no wrap issue). Per-participant: mean midpoint, SD of midpoint, mean onset, mean total sleep time (sleep epochs within period), sleep efficiency, WASO. Sleep Regularity Index = 200*P(same state at t and t+24 h) - 100 over valid epochs.
4.3 Rest-activity rhythm. IS and IV from hourly mean counts (Witting; p=24): IS = N*sum_h(xbar_h - xbar)^2 / (24*sum_i(x_i - xbar)^2); IV = N*sum_i(x_i - x_{i-1})^2 / ((N-1)*sum_i(x_i - xbar)^2); missing hours skipped. Mean 24-h profile (1-min resolution, circularly smoothed): L5 = lowest 5-h mean, M10 = highest 10-h mean, RA = (M10-L5)/(M10+L5); L5 and M10 onset clock times (circular means reported).
4.4 CPT-II (columns Trial1..360 = stimulus code, Response1..360 = RT ms, -1 = no response). Stimulus code 0 is the non-target X (10% of trials with ~55% no-response pooled; codes 1-15 are the other letters; decoded from pooled frequencies only). Hit = response to non-X with 100 <= RT <= 2000 ms. Omission = non-X trial with Response -1 (percentage of 324 expected non-X trials). Commission = response to X. Anticipations (RT<100) excluded. RT variability = SD of hit RTs (ms); also CV = SD/mean (secondary). Block of 60 trials = 6 blocks (trial order as recorded).
4.5 Heart rate. RR intervals; cleaned by 300-2000 ms and removal of beats differing >20% from the previous beat. 5-min windows with >=70% coverage; window HR = 60000/mean RR; window RMSSD. Resting HR = 10th percentile of window HRs (bpm). Resting RMSSD = 90th percentile of window RMSSD is NOT used; RMSSD secondary = median window RMSSD.

## 5. Secondary outcomes (BH FDR applied separately across this family; reported as exploratory)
Group differences (ADHD vs control): mean sleep midpoint (predicted later); mean sleep onset; TST; sleep efficiency; WASO; SRI (predicted lower); IV (higher); RA (lower); L5 and M10 onset times; mean daytime M10 amplitude; resting HR (lower); median RMSSD; CPT RT SD, RT CV, omission %, commission %; vigilance decrement (mean RT SD of block 6 minus block 1) and ADHD x block trend.
Within-ADHD correlations: sleep-midpoint mean, SRI, IS, IV, RA with RT SD and omission %; resting HR and RMSSD with omission %; median RMSSD with RT SD (predicted +).
H06 subgroup test (key secondary): flagged "delayed/irregular" = mean midpoint > pooled 75th percentile OR midpoint SD > pooled 75th percentile (pooled across both groups with valid data). Fisher exact test, one-sided (ADHD more often flagged), OR with 95% CI (Haldane-corrected bootstrap); within ADHD, flagged vs non-flagged RT SD (Mann-Whitney, Hedges g).
Variance heterogeneity: Brown-Forsythe test on mean midpoint and on midpoint SD (ADHD larger spread predicted).
Group difference in correlation (ADHD vs control) for P3 and P4 variables (Fisher z), to see whether ties to RT variability are ADHD-specific.
Sensitivity: unmedicated-only; adjusted (sex, age band, MADRS); alternative sleep scoring (threshold rule); Welch t alongside Mann-Whitney.

## 6. Statistics
- Effect size Hedges g (pooled SD with small-sample correction J), 95% CI by percentile bootstrap (10,000 resamples, stratified by group, seed 20261210). overlap_pct = 2*Phi(-|g|/2)*100.
- Group tests: Mann-Whitney U (primary), Welch t (reported). Correlations: Spearman rho, 95% CI by bootstrap (10,000), p from scipy spearmanr.
- Multiplicity: BH across P1-P4 (family 1); BH across secondary family (family 2).
- Power (reported honestly, from actual n): minimum detectable g at 80% power, alpha .05 two-sided, via noncentral t; minimum detectable rho via Fisher z; also at the BH-adjusted alpha of 0.0125 (Bonferroni bound for 4 primaries). Nominal power for a subset effect: a mean difference of g in a population where only a fraction f of ADHD carries a shift d is approximately f*d, so a subset of 30% with a large shift (d=1) gives g about 0.3 and is NOT detectable here; non-significant results cannot rule out a subset mechanism.

## 7. Decision rules for H06 / H07 tagging in observations.json
- An observation record is tagged `supports` H06/H07 only if its own preregistered test shows the predicted sign and (primaries) q<0.05 or (secondary) BH q<0.05.
- Tagged `undercuts` if the point estimate is in the predicted direction with |effect| < 0.2 (g) / |rho| < 0.15 or in the opposite direction, AND the test is not significant in the predicted direction. Because of low power this means "prediction failed in this sample", not "hypothesis refuted"; the record notes state this.
- Otherwise the record carries neither tag (inconclusive).
- All own_analysis records are grade Limited.
