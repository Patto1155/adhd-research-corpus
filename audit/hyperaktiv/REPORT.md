# HYPERAKTIV: tests of H06 (sleep/body-clock subset) and H07 (arousal subset)

Preregistration: `PREREGISTRATION.md` (written before any group-wise outcome; sha256 in `PREREGISTRATION.sha256`). Code: `features.py`, `analysis.py`, `make_observations.py`. Tables: `results.csv`, `power.json`, `descriptives.json`. Analysis by an AI agent, December 2026; report text saved by the main session from the agent's draft.

## 1. Data
- Source: OSF https://osf.io/3agwr/ (licence field CC-BY 4.0; wiki terms: open for research and education; competitions and commercial use need written permission). Paper: Hicks et al. 2021, ACM MMSys, doi 10.1145/3458305.3478454. The full text was not read (publisher blocks automated access); variables come from the OSF wiki, GitHub README and the CSVs.
- **Controls are 52 psychiatric patients, not healthy people**: bipolar 24/52, unipolar depression 14, anxiety 35 (ADHD group: 18, 17 and 22 of 51).
- N = 103. Female 55% vs 48%. Age is a 1–4 band code (labels unverified). ASRS 47.5 vs 32.7; WURS 52.8 vs 29.0; MADRS 13.2 vs 14.4.
- Availability: actigraphy 85, heart rate 80, CPT-II 99 (97 usable). Actigraphy exclusions 14 of 85 (`exclusions.csv`). Usable: rhythm 76, sleep 71.
- Medication: only 1 participant on a stimulant; mostly antidepressants, mood stabilisers, antipsychotics, benzodiazepines.

## 2. Methods
1-minute counts; non-wear = zero runs of 120 min or more; Cole-Kripke sleep scoring; main sleep period per night; IS and IV from hourly means; RA, L5, M10 from the 24-hour profile; sleep regularity index. CPT-II: hits 100–2000 ms, omissions, reaction-time SD. Heart rate: cleaned RR intervals, 5-minute windows, resting HR = 10th percentile. Hedges *g* with stratified bootstrap CI (10,000), Mann–Whitney p, Spearman rho with bootstrap CI, Benjamini–Hochberg FDR across the 4 primaries.

## 3. Results
| Preregistered test | n | Effect (95% CI) | p | q | As predicted? |
| :-- | :-- | :-- | --: | --: | :-- |
| P1 sleep-midpoint SD, ADHD − control (pred. higher) | 35 v 36 | *g* −0.45 (−0.88, −0.01) | 0.049 | 0.19 | No, opposite |
| P2 interdaily stability (pred. lower) | 38 v 38 | *g* +0.23 (−0.22, 0.69) | 0.37 | 0.50 | No, opposite |
| P3 within ADHD: midpoint SD vs RT SD (pred. +) | 34 | rho 0.27 (−0.03, 0.54) | 0.12 | 0.23 | Direction yes, not significant |
| P4 within ADHD: resting HR vs RT SD (pred. −) | 37 | rho 0.05 (−0.29, 0.40) | 0.75 | 0.75 | No |

- Delayed/irregular subgroup: 40% of ADHD vs 47% of controls (OR 0.75, 0.29–1.85).
- Positive control (the task works): RT SD *g* 0.62 (0.28–0.97), omissions *g* 0.74, commissions *g* 0.89 (all q < 0.01).
- Unmedicated only: P1 *g* −0.76 (−1.27, −0.27). Adjusted for age band, sex and depression: P3 partial rho 0.37 (0.005–0.65), p = 0.04 (sensitivity only).
- Power: minimum detectable *g* about 0.65–0.8 and rho about 0.45–0.54. A subset effect (30% of people shifted by *d* = 1) gives a group *g* near 0.3, which this sample cannot detect.

## 4. Verdicts
- **H06 not supported here.** Adults with ADHD were not later or more irregular sleepers than psychiatric controls (irregularity was nominally lower), rhythms did not differ, and the delayed/irregular subgroup was not over-represented.
- **H07 not supported here.** Resting heart rate was unrelated to reaction-time variability.
- These are failed predictions in one small clinical sample (grade Limited), not refutations. The comparison group is bipolar-heavy and likely sleeps irregularly itself, and subset effects are below what this sample can detect.

## 5. Deviations
1. Heart-rate cleaning: RR = 2000 ms is a device dropout code; values of 1999.5 ms or more were dropped after a group-blind check showed impossible resting rates.
2. Unspecified details fixed in code: IV denominator uses valid successive pairs; nights need 80% valid epochs.
3. Questionnaire secondary analyses not run.
4. Cole-Kripke gave implausible sleep totals (4.3 h); a threshold rule (8.3 h) gave the same direction for all primary sleep contrasts. Cole-Kripke kept because it was preregistered.

## 6. Limitations
Psychiatric, bipolar-heavy controls; highly comorbid ADHD group; 34–38 per group; 16% of actigraphy excluded; about one week of data with no sleep diary and an unvalidated count scale; heart-rate recordings not time-matched; CPT stimulus coding inferred; paper not read; single cross-sectional study.
