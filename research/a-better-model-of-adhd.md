# Beyond the label: a working model of ADHD

This is a working paper for editors, not a reader page. It maps the research gathered in this repository onto one question: is "ADHD" a single thing, or a useful label over several more basic processes? It ends with a model, stated as a set of hypotheses, each graded by how well the research supports it.

Every claim below either cites the evidence catalogue or is marked **Hypothesis**. Evidence records, with study design, sample, effect size and verification status, are in [`audit/catalogue/catalogue.jsonl`](../audit/catalogue/catalogue.jsonl) (schema in [`SCHEMA.md`](../audit/catalogue/SCHEMA.md)). The hypotheses and the PMIDs for and against each one are in [`audit/theory/hypotheses.json`](../audit/theory/hypotheses.json). Compiled December 2026 by AI agents reading PubMed abstracts, with all PMIDs re-checked by script; no clinician has reviewed it.

## The short version

ADHD is real in the sense that matters: the traits are highly heritable, they cause impairment, and treatment helps. But the evidence does not support ADHD as one condition with one cause and one brain signature. It fits better as the label for the high end of a continuous dimension, produced by several partly separable processes that reach a similar surface: unstable, hard-to-sustain engagement with tasks that are not immediately rewarding. Whether a person crosses the diagnostic line depends partly on what their environment demands of them. Stimulant medicines appear to tune a general system that works for everyone, rather than repair a part that is broken only in ADHD.

That is a model, not a finding. The parts of it are graded below.

## What the evidence establishes

**It is a continuum.** Every taxometric study found, in children, adolescents and adults, points to a dimension, not a category, and a 2026 review of 14 such studies concluded the same (PMID 42857221). Impairment rises smoothly with symptom count, with no step at the diagnostic threshold (PMID 34041741). The genes that matter at the extreme also matter in the normal range (PMID 21923806).

**Genetic risk is mostly shared.** An estimated 84–98% of the variants that influence ADHD also influence other conditions (PMID 36702997). Cross-disorder analyses place ADHD in a broad neurodevelopmental group rather than as a separate entity (PMIDs 31835028, 35513722).

**There is no single ADHD brain.** Average differences are small: subcortical volumes differ by about *d* = 0.1–0.2 (PMID 28219628), so most people with and without ADHD overlap. When each person is compared with a normal range, their unusual regions rarely coincide: fewer than 7% of people with the same diagnosis share a deviating region (PMID 37580620). Brain classifiers fall to modest accuracy once circular analysis is excluded (PMID 30064848). Our own normative analysis of 740 children and young people aged 7–21 (ADHD-200 and Penn LEAD) agreed: no region was unusual in more than 12% of the ADHD group, and pairwise overlap of unusual regions was about 2% in both groups ([report](../audit/scans/analysis/REPORT.md); our analysis, **Limited**). A follow-up on 165 adults aged 21–50 (UCLA CNP; brain volumes, not surface measures) found no smaller cortex in adults with ADHD (mean *d* = +0.13; −0.01 after head size), the same scattered pattern of unusual regions, and no link between brain deviation and symptom severity. The children's regional pattern did not carry into adulthood (*r* = 0.09 across regions). One result, larger cerebellar white matter in ADHD (*d* = +0.70), runs against published work and is treated as a probable artefact until checked by eye ([adult report](../audit/scans/adults/analysis/REPORT.md); our analysis, **Limited**).

**The course is unstable.** In the MTA cohort, 64% moved in and out of remission, and only about 9% recovered and stayed recovered (PMIDs 34384227, 39431909).

**Different causes produce the same label.** Severe early deprivation raised ADHD rates about 4- to 7-fold in the English and Romanian Adoptees study (PMID 27264475). Very preterm birth carried about 5 times the odds (PMID 34901794). Being young for one's school year raises the chance of diagnosis (RR 1.34; PMID 31442562).

## Putting effects on one scale

The chart data in [`audit/theory/baselines.json`](../audit/theory/baselines.json) place ADHD differences next to familiar effects in people without ADHD, as standardised mean differences (*g*). The overlap figure is the share of the two groups' distributions that overlap.

| Comparison | Outcome | *g* | Overlap | PMID |
| :-- | :-- | --: | --: | :-- |
| One night without sleep vs rested | Lapses in simple attention | 0.78 | 70% | 20438143 |
| ADHD vs others, children | Reaction-time variability | 0.76 | 70% | 23872284 |
| Adults with ADHD vs others | Time to fall asleep (actigraphy) | 0.80 | 69% | 29477617 |
| One short night (2–6 h) vs normal | Sustained-attention reaction time | 0.51 | 80% | 38759474 |
| Adults with ADHD vs others | Stopping a response | 0.51 | 80% | 37300725 |
| ADHD vs others, 34 meta-analyses | Average of 253 thinking measures | 0.45 | 82% | 29106438 |
| Moderate alcohol vs sober | Stopping a response | 0.41 | 84% | 37277010 |
| Methylphenidate vs placebo, ADHD | Sustained attention | 0.42 | — | 27019103 |
| Methylphenidate vs placebo, no ADHD | Overall cognition | 0.21 | — | 32709551 |

The average ADHD difference on lab tests is about the size of the effect of one lost or shortened night. That does not show that ADHD is a sleep problem: a lifelong trait and a bad night can look alike on a short test and still have different causes. It does show that the lab "deficits" of ADHD are within the range of normal human states.

## The model: many routes, one surface, a threshold set by demand

**Hypothesis.** Several partly separable processes can each push a person toward the same surface pattern. Which ones a person has varies; most people with the diagnosis have more than one; some have none that current tests detect.

| ID | Route or claim | Status | Main evidence |
| :-- | :-- | :-- | :-- |
| H03 | Executive control and working memory | Well supported, present in a subset | PMIDs 15950006, 29705926, 29536801 |
| H08 | Delay and reward timing (steeper discounting, weaker reward anticipation) | Well supported; mechanism open | PMIDs 27722208, 23928090 |
| H06 | Sleep and body clock (later body clock, longer time to fall asleep) | **Hypothesis**, partly supported; failed our preregistered test against psychiatric controls | PMIDs 29477617, 41450833, 24581717; [HYPERAKTIV report](../audit/hyperaktiv/REPORT.md) |
| H07 | Arousal and state regulation | Mixed: real in slow, dull settings; EEG marker failed; resting heart rate did not track attention in our test | PMIDs 31722229, 23086616; [HYPERAKTIV report](../audit/hyperaktiv/REPORT.md) |
| H05 | Early adversity, prematurity, toxins | Well supported as routes to the label | PMIDs 27264475, 34901794 |
| H04 | Shared surface: unstable engagement (lapses, variable reaction times) | Well supported, not specific to ADHD | PMIDs 23872284, 24628425 |
| H10 | Threshold crossed when trait meets demand | **Hypothesis**, partly supported | PMIDs 34384227, 31442562 |

**Why "one surface".** Reaction-time variability is one of the most replicated lab differences (children *g* 0.76) and falls with stimulants (*g* −0.74), but adolescents and adults with ADHD cannot be told apart from other clinical groups on it (PMID 23872284), and sleep loss produces it in anyone (PMID 20438143). That is what a final common pathway looks like: robust, but not diagnostic of any one cause.

**Why "routes".** Executive, delay-related and timing problems are partly independent in the same children (PMID 20410727). Profiles found in ADHD also appear in children without ADHD (PMID 22474392), which suggests they are ordinary dimensions of variation, not ADHD-specific deficits. Between about 11% and 23% of diagnosed children show no measurable cognitive deficit at all, depending on the battery (PMIDs 29705926, 29536801).

**Why "set by demand" (Hypothesis).** The diagnosis needs impairment, and impairment depends on context. Fluctuating courses (PMID 39431909), relative-age effects (PMID 31442562) and apparent adult onset (PMID 25998281) all fit a trait that crosses a line when demands rise. No study has yet measured demand and symptoms together within people over time; that is the test.

## What the medicines tell us

**Hypothesis, moderately supported: stimulants tune a general system rather than correct an ADHD-specific deficit.**

- The "low dopamine" story is confounded by treatment. Striatal dopamine transporter levels look 14% higher in ADHD overall, but only in previously medicated patients, and lower in never-medicated ones (PMID 22294258). A year of methylphenidate itself raised transporter levels by 24% (PMID 23696790).
- In a PET study, D2/D3 receptor availability did not differ between groups, and methylphenidate's benefit depended on baseline performance regardless of diagnosis (PMID 24163364).
- Stimulants help people without ADHD too, by a small amount (methylphenidate SMD 0.21; PMID 32709551).
- At clinical doses methylphenidate blocks the noradrenaline transporter at least as strongly as the dopamine transporter (PMID 20691429).
- Against: never-medicated adults showed lower transporter and receptor availability in the reward pathway in one laboratory (PMIDs 19738093, 17126039), and reward-anticipation activity is lower in ADHD (PMID 23928090).

**Well supported: medicines change state, not course.** Benefit plateaus with dose while side-effect dropouts keep rising (PMID 42134365). The MTA medication advantage halved within about ten months of the trial ending (PMID 15060225) and was gone at 6–8 years (PMID 19318991). Response is not predicted by dopamine-transporter genotype (PMID 23588108) or, in a confirmatory trial, by EEG arousal (PMID 33388218).

## Our first preregistered test

We tested H06 and H07 in HYPERAKTIV, an open dataset of 51 adults with ADHD and 52 psychiatric patients without ADHD, with a week of wrist actigraphy, heart rate and a computerised attention test ([report](../audit/hyperaktiv/REPORT.md); our analysis, **Limited**). Predictions were written down before the outcomes were examined. The attention test showed the expected ADHD difference (reaction-time variability *g* 0.62). But adults with ADHD did not sleep later or more irregularly than the comparison group; if anything their sleep timing was more regular (*g* −0.45). Resting heart rate was unrelated to attention variability (rho 0.05). Two caveats limit what this means: the comparison group was mostly people with bipolar disorder, depression or anxiety, who may sleep irregularly themselves, and the sample could only detect large effects, not a subset. The sleep route therefore stays a hypothesis, now with one failed test against it.

## Candidate routes from the psychology (hypotheses, with evidence)

These are recorded as hypotheses, not findings. Each has its evidence and a stated way to break it in `audit/theory/hypotheses.json`.

| ID | Candidate route | Evidence so far | Status |
|---|---|---|---|
| H14 | Attentional lapses: occasional very slow responses | Our HYPERAKTIV analysis: lapse measure (tau) g = 0.65, normal spread unchanged; published tau effects d = 0.63–0.99 (PMID 23872284). Lapses did not grow over the session. | Candidate; one own sample, not replicated |
| H15 | Impulsive responding: fast, poorly inhibited | Commission errors g = 0.84; independent of lapses (rho = −0.07; both elevated in 10% vs 12% by chance). Matches chance-level co-occurrence in PMID 20410727. | Candidate; one own sample |
| H16 | Emotional dysregulation | Adult emotion dysregulation g = 1.17 vs healthy controls (PMID 32164655). Not yet tested by us: needs data with emotion, depression and anxiety scales together. | Candidate, untested |

([report](../audit/hyperaktiv/psych/REPORT.md); our analysis, **Limited**). An independent methodology review (`audit/methodology_critique.md`) found the brain-scan analyses need reassessment; they are treated as provisional.

## What this model predicts, and how to break it

Each hypothesis in [`hypotheses.json`](../audit/theory/hypotheses.json) carries a prediction and a result that would falsify it. The most decisive tests:

1. **Profile beats diagnosis.** If H03 is right, a person's cognitive profile (executive, reward-timing, arousal, sleep) should predict treatment response better than the diagnosis does. A trial that stratifies by profile would test this.
2. **Treat the sleep, shrink the ADHD (H06).** In people with a delayed body clock or disordered breathing, normalising sleep should reduce symptoms. Adenotonsillectomy in children with sleep-disordered breathing already shows a pre–post improvement (*g* 0.43; PMID 24581717), but without a control group.
3. **Demand drives fluctuation (H10).** Within-person tracking of demands and symptoms over months should show symptoms rising with demand, independent of treatment.
4. **Medication-naive imaging (H11).** A medication-naive PET study in children should show no consistent dopamine deficit if H11 is right.
5. **Brain biotypes (H09).** Any proposed biotype should fail to replicate in new samples unless it aligns with cognitive profiles.

## Limits of this paper

- Evidence was read at abstract level. Effect sizes come from abstracts and pooled analyses with their own biases.
- The common-scale comparisons mix lifelong traits with short experimental states; matching outcome is not matching cause.
- Our brain analysis used 2011-era children's data with large site effects and an unvalidated harmonisation step; adults are being added.
- The route list is not exhaustive. Emotion regulation is a candidate profile (PMID 32305325) not yet developed here.
- No clinician has reviewed this model. It is a map for further work, not advice.

Last reviewed: December 2026 · [How these pages are made](../08-reading-this-well/sources-and-guidelines.md) · [Not medical advice](../08-reading-this-well/not-medical-advice.md)
