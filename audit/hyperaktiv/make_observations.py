import json, pandas as pd, numpy as np
D="/home/user/adhd-research-corpus/audit/hyperaktiv"
r=pd.read_csv(f"{D}/results.csv").set_index("test")
URL="https://osf.io/3agwr/"
base_src=dict(type="dataset",pmid="",doi="10.1145/3458305.3478454",first_author="Hicks",year=2021,journal="Proc. 12th ACM Multimedia Systems Conference",
  paper_title="HYPERAKTIV: An Activity Dataset from Patients with Attention-Deficit/Hyperactivity Disorder (ADHD)",dataset="HYPERAKTIV",url=URL)
bands=["young_adult_18_25","adult_26_64"]
common_note=("Own analysis of open data (CC-BY 4.0 on OSF), preregistered in audit/hyperaktiv/PREREGISTRATION.md before outcomes were computed. "
 "Controls are psychiatric clinical controls (not healthy). Age bands in the file are coded 1-4 and the labels were not verified (paper full text unavailable), so age_bands are an assumption. "
 "Cole-Kripke scoring gave implausibly short sleep (mean TST about 4.3 h), so sleep-timing measures are low confidence. Underpowered for subset effects. Single sample, not replicated.")
def rec(i,title,finding,measure,comparison,metric,row,direction,n,sup,und,domain,extra=""):
    x=r.loc[row]
    return dict(id=f"OWN-HYPERAKTIV-{i:02d}",kind="own_analysis",title=title,finding=finding,source=base_src,design="own_analysis",
      design_detail="cross-sectional secondary analysis of open dataset, preregistered; ADHD n=51, clinical controls n=52 (n per test varies)",
      population=dict(group="ADHD vs clinical control" if "within" not in extra else "ADHD only",age_bands=bands,n=int(np.nansum([x.n_adhd,x.n_ctrl])) if not np.isnan(x.n_ctrl) else int(x.n_adhd),
                      setting="Norwegian psychiatric outpatients; wrist actigraphy ~1 week, 24 h RR intervals, CPT-II"),
      domain=domain,measure=measure,comparison=comparison,
      effect=dict(metric=metric,value=round(float(x.g),3),ci=[round(float(x.ci_lo),3),round(float(x.ci_hi),3)],p=round(float(x.p_mwu),4),direction=direction),
      overlap_pct=None if np.isnan(x.overlap_pct) else round(float(x.overlap_pct),1),grade="Limited",hypotheses=dict(supports=sup,undercuts=und),
      cited_on_pages=[],verification=dict(pmid_resolved=False,title_matches=False,abstract_read=False,by="script"),
      notes=common_note+extra,origin_file="audit/hyperaktiv/observations.json")
o=[]
o.append(rec(1,"Night-to-night variability of sleep timing was not higher in adults with ADHD than in clinical controls (it was lower)",
 "Preregistered primary P1: SD of nightly sleep midpoint (actigraphy), ADHD n=35 vs control n=36: Hedges g = -0.45 (95% CI -0.88 to -0.01), Mann-Whitney p=0.049, BH q=0.19. Predicted direction was higher in ADHD. Unmedicated-only: g = -0.76 (-1.27 to -0.27).",
 "SD across nights of actigraphic sleep-period midpoint (h)","ADHD minus clinical control","g","P1 sleep-midpoint SD (h)","lower_in_adhd",None,[],["H06"],["sleep"],
 " Prediction failed in this sample; not significant after FDR. Controls include many with bipolar disorder (24/52), which may drive irregularity in the comparison group."))
o.append(rec(2,"Rest-activity rhythm regularity (interdaily stability) did not differ between adults with ADHD and clinical controls",
 "Preregistered primary P2: interdaily stability, ADHD n=38 vs control n=38: g = 0.23 (95% CI -0.22 to 0.69), p=0.37, q=0.50. Predicted lower IS in ADHD; observed point estimate in the opposite direction.",
 "Interdaily stability (hourly means, Witting)","ADHD minus clinical control","g","P2 interdaily stability","higher_in_adhd",None,[],["H06"],["sleep"]))
o.append(rec(3,"In adults with ADHD, night-to-night sleep-timing variability and CPT-II reaction-time variability were weakly positively correlated, not significantly",
 "Preregistered primary P3, within ADHD (n=34): Spearman rho = 0.27 (95% CI -0.03 to 0.54), p=0.12, q=0.23. Direction as predicted (more irregular sleep, more variable RTs); controls rho = -0.15. Partial rho adjusting for age band, sex and MADRS = 0.37 (0.005 to 0.65), p=0.04 (sensitivity only).",
 "Spearman correlation: sleep-midpoint SD vs within-person SD of CPT-II hit RTs","within ADHD","r","P3 midpoint SD ~ CPT RT SD (ADHD)","higher_in_adhd",None,[],[],["sleep","attention"],
 " Inconclusive: right sign, CI includes zero, not significant after FDR. Tagged to neither support nor undercut H06."))
o.append(rec(4,"Resting heart rate did not predict CPT-II reaction-time variability in adults with ADHD",
 "Preregistered primary P4, within ADHD (n=37): Spearman rho = 0.05 (95% CI -0.29 to 0.40), p=0.75, q=0.75. Predicted negative (lower arousal, more variable). Unmedicated only: rho = 0.13 (-0.26 to 0.51). Median RMSSD vs RT SD rho = 0.13.",
 "Spearman correlation: resting HR (10th percentile of 5-min windows) vs CPT-II RT SD","within ADHD","r","P4 resting HR ~ CPT RT SD (ADHD)","no_difference",None,[],["H07"],["arousal","attention"],
 " Prediction failed in this sample; CI cannot exclude |rho| up to about 0.4 (minimum detectable rho 0.45 at 80% power). HR was a 24-h recording with variable length; resting HR proxy is crude."))
o.append(rec(5,"A 'delayed or irregular sleep' cluster was not over-represented in adults with ADHD",
 "Preregistered H06 subgroup test: flagged (mean midpoint or midpoint SD above the pooled 75th percentile) in 14/35 ADHD (40%) vs 17/36 controls (47%); odds ratio 0.75 (95% CI 0.29 to 1.85), one-sided Fisher p=0.80. Within ADHD, flagged vs non-flagged CPT RT SD: g = 0.22 (-0.32 to 1.27), p=0.06 (n=13 vs 21).",
 "Proportion in delayed/irregular sleep cluster","ADHD vs clinical control","OR","S H06 subgroup: delayed/irregular flag","no_difference",None,[],["H06"],["sleep"],
 " Cut-offs are sample-derived (pooled P75), so this is a relative, not absolute, definition of a delayed cluster. A subset effect would need many more participants to detect."))
x=r.loc["S CPT RT SD"]; y=r.loc["S omission %"]
o.append(dict(id="OWN-HYPERAKTIV-06",kind="own_analysis",title="Positive control: adults with ADHD had more variable CPT-II reaction times and more omissions than clinical controls",
 finding=f"CPT-II RT SD: ADHD n={int(x.n_adhd)} vs control n={int(x.n_ctrl)}, g = {x.g:.2f} (95% CI {x.ci_lo:.2f} to {x.ci_hi:.2f}), p={x.p_mwu:.4f}; omission %: g = {y.g:.2f} ({y.ci_lo:.2f} to {y.ci_hi:.2f}), p<0.001. Confirms the attention measure separates the groups even against psychiatric controls.",
 source=base_src,design="own_analysis",design_detail="cross-sectional secondary analysis of open dataset; secondary (not primary) outcome",
 population=dict(group="ADHD vs clinical control",age_bands=bands,n=int(x.n_adhd+x.n_ctrl),setting="Norwegian psychiatric outpatients, CPT-II"),
 domain=["attention"],measure="CPT-II RT SD (ms)",comparison="ADHD minus clinical control",
 effect=dict(metric="g",value=round(float(x.g),3),ci=[round(float(x.ci_lo),3),round(float(x.ci_hi),3)],p=round(float(x.p_mwu),4),direction="higher_in_adhd"),
 overlap_pct=round(float(x.overlap_pct),1),grade="Limited",hypotheses=dict(supports=[],undercuts=[]),cited_on_pages=[],
 verification=dict(pmid_resolved=False,title_matches=False,abstract_read=False,by="script"),
 notes="Secondary outcome, BH q<0.01. CPT-II stimulus coding (code 0 = X non-target) was inferred from pooled trial frequencies, not from documentation. "+common_note,origin_file="audit/hyperaktiv/observations.json"))
for x in o:
    if x['id'] in('OWN-HYPERAKTIV-03','OWN-HYPERAKTIV-04'): x['population']['group']='ADHD only'
json.dump(o,open(f"{D}/observations.json","w"),indent=1)
print(len(o))
