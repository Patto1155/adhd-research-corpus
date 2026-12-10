# Independent methodology and ethics critique

Read-only review of the working paper, hypotheses, HYPERAKTIV and scan reports, catalogue, brain3d and sampled reader pages. No clinician or statistician was consulted.

## Ranked issues

### HIGH

**H1. brain3d asserts an untested result.** The game slide (`research/brain3d/index.html`) says "After 20 tries most people sit around chance, and so do computer clustering algorithms." No human guessing data exist and no supervised classifier was run; `audit/scans/analysis/REPORT.md` only ran unsupervised k-means, which says little about whether a classifier could separate groups. The last slide's "individual brains can't be sorted" is plausible (cf. PMID 30064848) but is not shown by your analysis.
Fix: delete the "chance" sentence, or run a site-held-out cross-validated classifier and report AUC with CI.

**H2. Framing can be read as "ADHD isn't real".** The working paper opens well ("real in the sense that matters"), but the visualiser (title "Is there an 'ADHD brain'?", a game, "Not as a type of brain") does not carry that, and a title or screenshot travels alone. The last slide also adds a causal gloss ("consistent with delayed or reduced growth") on a result with unvalidated harmonisation and probable motion artefact.
Fix: first slide states "ADHD is real, heritable, impairing and diagnosed from history, not scans; lack of a brain test is not lack of a condition." Remove the growth gloss. Rename the game "What one child's scan looks like".

**H3. The scan analyses cannot bear the weight the paper and hypotheses.json put on them.** Your own limitations list the problems but they are not carried into the headline or H09 ("OWN" is listed under supports):
- Site is confounded with diagnosis (Pittsburgh 0 ADHD/89 controls; NYU holds 42% of ADHD); 2011-era FreeSurfer with no QC; child motion mimics thinning and is higher in ADHD, which is precisely the "negative deviations at ages 5-9" finding.
- Home-made, unvalidated ComBat with diagnosis preserved, then a normative model fitted on harmonised data.
- Adults: n=41 ADHD, ADHD overrepresented on the second scanner (20/41 vs 23/124), minimum detectable d 0.50, child pattern did not carry over (r=0.09), and the head-size-adjusted Jaccard result flips (p 0.002 vs 0.75).
- "No region >12%" and "~2% overlap" are what regional noise on 171 correlated measures looks like; 96% of both groups have an extreme region. Low overlap is as much evidence of noise as of "many routes", and no null benchmark is shown.
Fix: demote H09's own-analysis support to "uninformative"; do not cite scans for "many routes". Add a within-site diagnosis-permutation null for the overlap numbers; run MRI QC (Euler number/motion) before further use.

**H4. Forking paths across datasets are unmanaged.** BH is applied within analyses (4 primaries; 171 regions) never across them. On the same open data you have run: HYPERAKTIV (4 primaries, ~40 secondaries, then a second analysis written after the RT-SD effect was seen), ADHD-200 (group, burden, Jaccard, clustering, age bands, site splits, with/without Penn), and UCLA (adjusted/unadjusted, SynthSeg check). Several choices were made after seeing data (HR cleaning, Penn-exclusion variants, Cole-Kripke kept despite 4.3-hour sleep). Mapping to hypotheses by direction-only rules is flexible both ways: failures become "underpowered, not refuted", successes become "supported".
Fix: keep one register of every test run per dataset (including exploratory), report the total, and say which results survive correction over it. For each H, fix in advance what result at what power counts as disconfirmation.

### MEDIUM

**M1. "Preregistered" is generous.** Both documents were written and executed by the same AI agent on the same day (git 499f7b9 05:37, a03ab3c 12:43, 2026-12-10), with no external timestamp; a SHA-256 file proves nothing without one. The data had been partly inspected (PREREG 0 of the first), and the second PREREG admits P1 was already known. The second P3 test ("rho<0.3, CI upper<0.5") is a low-power non-inferiority bar, and the report's own CI (-0.35 to 0.20, n=50) cannot exclude moderate association, yet the verdict reads "Supported". Independence of lapses and commissions is read as "separate routes", but commission % rests on 36 non-target trials per person; low reliability attenuates correlations toward zero, so independence may be a measurement artefact.
Fix: call these "pre-specified"; register on OSF before touching new data; report reliability of tau and commission % and disattenuate; replace "Supported" for P3 with "consistent with, low power".

**M2. Nulls are over-read as failures.** The paper table says H06 "failed our preregistered test". With 35-38 per group (minimum detectable g 0.65-0.8), bipolar-heavy controls (24/52) who likely sleep irregularly, and 16% actigraphy exclusion, it is uninformative. Same for HR-RT rho 0.05 (CI -0.29 to 0.40). "Elevated" defined as above the 90th percentile of 47 clinical controls is unstable and not transferable.
Fix: report equivalence bounds (TOST) or Bayes factors; label "inconclusive"; use age-sex norms from larger reference samples.

**M3. Causal and mechanistic language exceeds designs.** Cross-sectional case-control data are described as routes, drivers and phenocopies. The effect-size table equates a night of lost sleep with the ADHD gap (the paper concedes the confound, but the table invites "ADHD is a sleep problem"); effects from different tasks are not commensurable. The "many routes" model is near unfalsifiable as written ("most have more than one; some have none that current tests detect").
Fix: specify what distinguishes real separable routes from measurement error (reliability-corrected correlations; a multi-profile latent model beating one factor on held-out data), and add a "how this model could be wrong" section.

**M4. Evidence grading.** Own analyses are capped at Limited (good), but: "OWN" counts toward H09 status; statuses ("well_supported") derive from counts of PMIDs, with no risk-of-bias, publication-bias or overlap-of-primary-studies appraisal; effect sizes were extracted from abstracts by AI; animal (EV-00637, mouse TAAR1) and lactation-database entries sit in the same grading as human trials. Extraction error rate is unmeasured across 929 records.
Fix: human check of 50-100 random records against full text and report the error rate; exclude OWN from status; cap grade by design (animal/abstract-only cannot reach "well_supported").

**M5. Medication wording.** Disclaimers and crisis lines are good. But "ADHD medicines do not cure", "no high-certainty evidence of long-term benefit for any treatment", "medicines change state, not course" and "stimulants help people without ADHD too" are accurate yet can be lifted to justify stopping treatment or to dismiss it as enhancement.
Fix: in the paper next to H11/H12, a box: "Nothing here shows treatment is ineffective or unnecessary; benefit while taking is real and well established. Do not change medication based on this document."

**M6. Licences and redistribution.** The repo commits per-participant HYPERAKTIV features (OSF: CC-BY 4.0, but README says commercial use and competitions need written permission) and `research/brain3d/data.json` carries 740 per-child z-profiles with diagnosis from ADHD-200 (INDI non-commercial, citation, no re-identification) and Penn LEAD (terms not documented in repo). Fields are only dx plus z-values (no ID, age or sex), so re-identification risk is low, but redistribution of per-child derivatives may not be permitted. HBN actigraphy is NDAR-ID keyed with no licence seen; keep it out. `audit/data_sources.md` honestly flags unverified items.
Fix: DATA_LICENCES.md (dataset, licence, citation, what is redistributed); confirm terms; ship aggregates or a synthetic example in the public bundle; include required acknowledgements.

### LOW

**L1.** State the author's personal interest (own diagnosis/medication, funding) and "independent researcher" affiliation plainly, plus AI authorship and no clinical review (the paper does the latter already).
**L2.** Nothing is replicated; the best next step is replicating the HYPERAKTIV profile analysis in a second open sample, not more hypotheses.

## Preprint?

Conditionally yes, for the evidence-mapping method and the hypothesis register presented as hypothesis-generating, with the HYPERAKTIV analyses as exploratory. Not yet as "a better model of ADHD", and not with the scan results as support. Misinformation risk is highest for a quotable abstract ("there is no ADHD brain", "stimulants tune a general system"). Needs: limitations above the abstract, plain-language summary, AI-authorship and competing-interest statement, and external review before posting.

## Safe-to-publish checklist

- [ ] Remove or verify the "chance" claim; "ADHD is real" statement on brain3d slide one.
- [ ] Demote scan results to exploratory; remove OWN from supports.
- [ ] Permutation null for overlap statistics; MRI QC and motion measure.
- [ ] One register of all tests per dataset with family-wise totals.
- [ ] External timestamped registration for future work; relabel past "preregistered".
- [ ] Nulls as inconclusive with equivalence bounds.
- [ ] Human audit of random catalogue sample; error rate reported.
- [ ] Medication box and misuse note.
- [ ] DATA_LICENCES.md; per-child data removed from public data.json unless licence permits.
- [ ] Plain-language summary; competing-interest and AI-authorship statement.
- [ ] Review by at least one clinician, one statistician/imaging methodologist, ideally one person with ADHD; record the feedback.

## Three things done well

1. Honest self-limiting: own results graded at most Limited, opposite-direction results reported, the cerebellar finding flagged as probable artefact, deviations documented.
2. Reader pages: short answers, effect sizes with overlap, "uncertain or debated" sections, crisis resources, and the correct point that a threshold on a continuum (like blood pressure) does not make a condition unreal.
3. Verification infrastructure: scripted PMID checks, a structured catalogue and schema, per-hypothesis falsifiers, and a data-access audit that marks unverified items rather than guessing.
