# Adult brain-volume analysis (UCLA CNP) with SynthSeg child check

**Bottom line:** in 165 adults (41 ADHD, 124 controls) we found no smaller cortex in ADHD, the same individually scattered deviations seen in children, and no link between brain deviation and symptoms. One significant result (larger cerebellar white matter in ADHD) is probably an artefact.

## Data and method
- **Scans:** UCLA CNP ds000030 T1 (OpenNeuro), adults aged 21–50. Plus 119 ADHD-200 children (KKI, NYU, OHSU) as a tool check. One scan per group excluded because the crop window may have cut off part of the brain.
- **Segmentation:** SynthSeg 2.0 (FreeSurfer 7.4.1) on CPU, giving 68 Desikan cortical volumes and subcortical volumes. No thickness or surface area; see `../README.md`.
- **Model:** each region was fitted on controls with age, age², sex and scanner (sites for children). Controls were scored out-of-fold (10-fold) and ADHD with the full model. The primary analysis is unadjusted; the secondary adds intracranial volume.
- **Scanner confound:** UCLA used two scanners, and ADHD participants were far more often on the second (20/41 vs 23/124 controls). Scanner is a covariate. `ucla_scanner.csv` is taken from the BIDS sidecars.
- **Code:** `adult_analysis.py` → `results.json`, `group_*.csv`; `make_observations.py` → `../../analysis/observations_adults.json`.

## Results (adults, unadjusted / head-size adjusted)
| Measure | ADHD | Control |
|---|---|---|
| Mean d, cortical parcels | +0.13 / −0.01 | — |
| FDR-significant regions | 2 / 2 (both cerebellar WM) | — |
| ≥1 region with \|z\|>2 | 90% / 95% | 71% / 91% |
| Max % extreme in one region | 15% | — |
| Jaccard overlap of extreme regions | 0.027 / 0.035 | 0.025 / 0.023 |
| Burden vs ASRS (rho) | −0.05 / +0.06 | — |

- **Cerebellar white matter:** left d = +0.70 (0.34 to 1.06), right +0.65. This runs opposite to meta-analyses, and the label has low contrast and sits near the crop boundary. It is not a finding until checked visually.
- **Power:** the smallest effect detectable at 80% is d = 0.50, so effects the size of the children's (−0.2) cannot be excluded.
- **Pattern across ages:** adult vs child regional d, r = 0.09. Tool check: SynthSeg child vs FreeSurfer child, r = 0.45 (the tools agree moderately). The child subset itself showed 0 FDR-significant regions (n = 119).
- **The head-size-adjusted Jaccard difference** (p = 0.002) is not seen unadjusted (p = 0.75); treat it as unstable.

## Limits
- Volumes are not area. The children's signal was area.
- Single study, two scanners, community adults, small ADHD n.
- No medication history used.
