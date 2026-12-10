# Preregistration: what is the ADHD reaction-time variability made of, and do the deficits form separate routes? (HYPERAKTIV CPT-II)

Written 2026-12-10 BEFORE any of the outcomes below were computed. Frozen once written; SHA-256 in `PREREGISTRATION.sha256`. Changes are reported only under DEVIATIONS in REPORT.md.

## 0. What has already been seen (honest disclosure)
- The earlier preregistered HYPERAKTIV analysis (`../REPORT.md`) already computed group differences in CPT RT SD (g 0.62), omission % and commission %, and RT SD by block. Those results are known to the authors. The ex-Gaussian parameters, the profile/overlap analyses and the block-wise tau below have NOT been computed.
- So P1 is partly anticipated by the known RT SD effect; its value is in the decomposition (P2), not the direction.

## 1. Hypotheses (from `audit/theory/hypotheses.json` and the psychology literature)
- State-regulation / lapse account: ADHD variability is driven mainly by occasional very slow responses (ex-Gaussian tau), not by a widening of the normal response distribution (sigma).
- Separate routes (dual/triple pathway): impairments in lapses (tau), inhibitory control (commission errors) and slowed/careful responding are partly independent across individuals with ADHD.
- Time-on-task: lapses grow over the session more in ADHD (cognitive-energetic model).

## 2. Data, groups, exclusions
- `/home/user/hyperaktiv_raw/CPT.csv`, trial-level (360 trials; Trial code 0 = non-target as decoded earlier, Response ms, -1 = no response).
- Groups as before: ADHD = `ADHD==1`, clinical control = `ADHD==0`.
- Same exclusions as `../features.py`: fewer than 300 trials or fewer than 100 valid hits (100–2000 ms).
- Hits only (target trials with 100–2000 ms response) enter RT models.
- Sensitivity: unmedicated only (MED==0), and adjustment for sex, age band, MADRS (as in the first preregistration).

## 3. Measures
- Ex-Gaussian fit per person by maximum likelihood (`scipy.stats.exponnorm`, parameters mu, sigma, tau in ms) on all hits. Fits with tau < 1 ms or failure to converge are set missing. Per block-half (trials 1–180, 181–360) fits for P4, same rules, requiring >= 50 hits per half.
- Commission % (responses to non-targets) and omission % as already defined.

## 4. Confirmatory predictions (alpha .05 two-sided; BH-FDR across P1–P4 reported alongside)
- P1: tau higher in ADHD than controls. Mann-Whitney U; Hedges g with bootstrap 95% CI (5000 resamples).
- P2: the group effect is larger for tau than for sigma. Statistic: g_tau − g_sigma, bootstrap 95% CI excluding 0 (resampling participants within group).
- P3 (separate routes): within ADHD, define "elevated" as above the 90th percentile of controls, separately for tau and for commission %. Prediction: elevation on tau and elevation on commission are NOT strongly associated: the Spearman rho between tau and commission % within ADHD is < 0.3, and the 95% CI upper bound of rho is < 0.5. Also reported: the percentage of ADHD participants elevated on neither, tau only, commission only, both, against the percentage expected if independent.
- P4: increase in tau from first to second half is greater in ADHD (difference of differences; Mann-Whitney on per-person change; Hedges g).

## 5. Falsification
- P1/P2 fail if tau is not higher in ADHD or if g_tau − g_sigma CI includes 0 or is negative (variability is not lapse-dominated).
- P3 fails (single-route reading favoured) if rho >= 0.5 or the "both elevated" share is more than twice the share expected under independence.
- P4 fails if the change in tau is not greater in ADHD.

## 6. Exploratory (labelled as such)
- mu (speed of typical responses) group difference; within-ADHD Spearman of tau, sigma, commission % with ASRS; same profile split using omission % instead of tau; a 3-variable k-means (tau, commission, mu; z-scored on controls) with silhouette, reported only as description.

## 7. Power (stated in advance)
- About 48 ADHD vs 49 controls with valid CPT. 80% power for g ≈ 0.57 (two-sided .05). P3 correlation CI half-width at n≈48 is about ±0.27, so P3 can only distinguish "weak" from "strong" association.
