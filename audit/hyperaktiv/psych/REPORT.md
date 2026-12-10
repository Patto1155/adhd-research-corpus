# HYPERAKTIV CPT-II: lapses, impulsive errors and separate routes (preregistered)

Preregistration: `PREREGISTRATION.md` (committed before analysis, a03ab3c). Code: `analysis.py` → `results.json`, `features_exgauss.csv`.
Sample: 50 adults with ADHD vs 47 psychiatric clinical controls with valid CPT data.

## Bottom line
- ADHD reaction-time variability is **occasional lapses**: tau g = 0.65. The spread of normal responses was unchanged (sigma g = −0.09).
- **Lapses and impulsive errors are independent** across people with ADHD (rho = −0.07). Elevation on both was as rare as chance predicts.
- Lapses did **not** grow over the session.

## Confirmatory results
| Prediction | Result | Verdict |
|---|---|---|
| P1 tau higher in ADHD | g = 0.65 (0.32 to 0.99), p < .001, q = .002; median 94 vs 69 ms | **Supported** |
| P2 group effect larger for tau than sigma | g_tau − g_sigma = 0.74 (0.32 to 1.21) | **Supported** |
| P3 lapses and commission errors weakly related in ADHD | rho = −0.07 (−0.35 to 0.20); profiles below | **Supported** |
| P4 tau rises more over session in ADHD | g = 0.23 (−0.17 to 0.61), p = .34 | **Not supported** |

P3 profiles within ADHD, using "elevated" as above the controls' 90th percentile (expected if independent in brackets):
- neither 38% (40%)
- lapses only 16% (14%)
- impulsive errors only 36% (34%)
- both 10% (12%)
- Fisher OR = 0.66, p = .75

## Robustness
- **Unmedicated only (36 vs 29):** tau g = 0.74, sigma g = −0.19, difference 0.94 (0.39 to 1.55).
- **Adjusted for sex, age band and depression (MADRS):** tau +30 ms (p = .003), commission +20 points (p < .001), sigma n.s.

## Exploratory (not preregistered as tests)
- **Typical responses were faster in ADHD** (mu g = −0.44). Together with more commission errors (g = 0.84), this fits a fast, impulsive response style rather than general slowness.
- **Within ADHD, self-rated symptoms (ASRS)** track commission errors (rho = 0.49, p < .001) and faster mu (rho = −0.40), but **not lapses** (rho = 0.12).
- **Omission vs commission profile:** 32% neither, 22% omission only, 24% commission only, 22% both (rho = 0.16).

## Interpretation
- **Two distinguishable lab signatures sit side by side in adult ADHD:** attentional lapses and impulsive responding. They don't travel together across people, which fits the dual- or multiple-pathway idea and the many-routes model.
- **The "lapses grow with fatigue" form of the state-regulation account wasn't supported** in a 14-minute task.
- **Self-rated symptoms relate to impulsivity, not lapses.** This suggests questionnaires may underweight the lapse route.

## Limits
- Single sample with psychiatric controls (24/52 bipolar).
- Thresholds are relative to these controls.
- With n = 50, P3 can rule out a strong association (rho ≥ 0.5), not a moderate one.
- Commission % rests on only 36 non-target trials per person.
- Not replicated.
