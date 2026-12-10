import json, math
r = json.load(open('results.json')); A, T, C = r['adults_raw'], r['adults_tiv'], r['children_synthseg_raw']
ov = lambda d: round(2 * 0.5 * math.erfc(abs(d) / 2 / math.sqrt(2)) * 100, 1)
src = dict(type='dataset', pmid='', doi='10.12688/f1000research.11964.2', first_author='Gorgolewski', year=2017, journal='F1000Research',
           paper_title='A high resolution 7-Tesla resting-state fMRI dataset ... / UCLA Consortium for Neuropsychiatric Phenomics LA5c (ds000030)',
           dataset='UCLA CNP ds000030 (OpenNeuro)', url='https://openneuro.org/datasets/ds000030')
pop = dict(group='ADHD vs community controls', age_bands=['young_adult_18_25', 'adult_26_64'], n=A['n_adhd'] + A['n_ctrl'],
           setting='Los Angeles community sample, 2 Siemens Trio 3T scanners; SynthSeg 2.0 volumes on CPU')
base = dict(kind='own_analysis', source=src, design='own_analysis', population=pop, domain=['brain_structure'], grade='Limited',
            cited_on_pages=[], verification=dict(pmid_resolved=None, title_matches=None, abstract_read=False, by='script'),
            origin_file='audit/scans/adults/analysis/results.json')
def rec(i, title, finding, measure, metric, val, ci, p, direction, sup, und, notes):
    return dict(base, id=f'OWN-ADULTSCAN-0{i}', title=title, finding=finding, design_detail=f"normative model fitted on adult controls (age, age^2, sex, scanner); ADHD n={A['n_adhd']}, controls n={A['n_ctrl']}",
                measure=measure, comparison='ADHD minus control', effect=dict(metric=metric, value=val, ci=ci, p=p, direction=direction),
                overlap_pct=ov(val) if metric == 'd' else None, hypotheses=dict(supports=sup, undercuts=und), notes=notes)
obs = [
 rec(1, 'Adults with ADHD did not have smaller cortical volumes than adult controls',
     f"Mean d across 68 cortical parcels = {A['mean_d_cortical']:+.2f} (unadjusted), {T['mean_d_cortical']:+.2f} after head size; 0 cortical parcels FDR-significant. Children (FreeSurfer, N=740) showed mean area d = -0.18.",
     'SynthSeg cortical parcel volumes (Desikan), normative z', 'd', round(A['mean_d_cortical'], 3), None, None, 'none',
     [], ['H03'], f"Min detectable d at 80% power = {A['min_detectable_d_80pct']:.2f}; small child-sized effects cannot be excluded. Volume, not area."),
 rec(2, 'Larger cerebellar white matter in adult ADHD group: probable artefact pending checks',
     'Left cerebellar WM d = +0.70 (95% CI 0.34 to 1.06), right +0.65; both FDR q < .05, persists with scanner and head-size covariates. Opposite direction to published meta-analyses (smaller cerebellum in ADHD).',
     'SynthSeg cerebellar white matter volume', 'd', 0.70, [0.339, 1.061], None, 'higher_in_adhd', [], [],
     'Not treated as a finding: wrong direction vs literature, SynthSeg cerebellar WM is a low-contrast label, crop window bottom near cerebellum, and scanner confounded with diagnosis. Needs visual QC.'),
 rec(3, 'Almost every adult is "extreme" somewhere; ADHD adults do not share a common unusual region',
     f"At least one region beyond |z|>2: ADHD {A['prop_ge1_extreme_adhd']*100:.0f}% vs controls {A['prop_ge1_extreme_ctrl']*100:.0f}% (unadjusted), {T['prop_ge1_extreme_adhd']*100:.0f}% vs {T['prop_ge1_extreme_ctrl']*100:.0f}% (head-size adjusted). Max share of ADHD group extreme in any one region {A['max_pct_adhd_extreme_any_region']:.0f}%. Jaccard overlap of extreme sets ADHD {A['jaccard_adhd']:.3f} vs control {A['jaccard_ctrl']:.3f}.",
     'count and overlap of |z|>2 regions', 'proportion', round(A['prop_ge1_extreme_adhd'], 3), None, None, 'mixed', ['H01'], [],
     'Replicates the child pattern of individually scattered deviations (child Jaccard 0.023 vs 0.019).'),
 rec(4, 'Brain deviation burden does not track adult ADHD symptom severity',
     f"Spearman rho between mean |z| and ASRS score = {A['burden_vs_asrs_rho']:+.2f} (n={A['burden_vs_asrs_n']}, p={A['burden_vs_asrs_p']:.2f}).",
     'mean |z| across regions vs ASRS total', 'rho', round(A['burden_vs_asrs_rho'], 3), None, round(A['burden_vs_asrs_p'], 3), 'none', [], ['H03'], ''),
 rec(5, 'Regional pattern of child differences does not carry into adulthood',
     f"Across 68 cortical parcels, correlation of adult d with child d: r = {r['pattern_agreement']['adult_vs_child_freesurfer_area_r']:.2f} (vs FreeSurfer child area) and {r['pattern_agreement']['adult_vs_child_synthseg_r']:.2f} (vs SynthSeg child subset). Tool check: SynthSeg child vs FreeSurfer child r = {r['pattern_agreement']['child_synthseg_vs_child_freesurfer_area_r']:.2f}.",
     'cross-region correlation of effect sizes', 'r', round(r['pattern_agreement']['adult_vs_child_freesurfer_area_r'], 3), None, None, 'none', [], [],
     'Consistent with a maturational-delay reading (child differences fade) but also with noise: adult n is small.'),
]
json.dump(obs, open('../../analysis/observations_adults.json', 'w'), indent=1)
print(len(obs))
