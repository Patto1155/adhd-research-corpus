# Open datasets for testing emotional dysregulation as a separate ADHD "route" (checked 2026-12-10)

Scope: no-DUA first. "Verified" = what I opened. Scratch copies of metadata are in /tmp/claude-0/s/195173184387/scratchpad/emo/. Nothing large downloaded. No dataset found has ADHD + DERS/ERQ + depression + anxiety + cognitive task, open, with item-level data. Every candidate has a gap.

## Ranked top 5 (usefulness x accessibility)

### 1. NSCH (Census, 2016-2025 public-use files), children 0-17
- URL: https://www.census.gov/programs-surveys/nsch/data.html ; variable list https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2024-NSCH-Topical-Variable-List.pdf
- Access/licence: public, no registration (US government data).
- N: ~50k+ per year; pooled years give hundreds of thousands. Ages by item (T1 0-5, T2 6-11, T3 12-17).
- ADHD: K2Q31A (ever), K2Q31B (current), K2Q31C (severity), K2Q31D (medication). No inattentive/hyperactive split.
- Emotion: K7Q70_R "argues too much" (T2, T3), K7Q85_R "stays calm and in control when challenged" (T2, T3), K6Q73_R "bounces back" (T1), CALMDOWN_R "trouble calming down" (T1), K2Q34A-C behaviour/conduct problem diagnosis and severity.
- Depression/anxiety: K2Q32A-C, K2Q33A-C (diagnosis, current, severity).
- Cognitive: none. Item-level: yes (single parent-report items). Parent-report, diagnosis-based, not validated scales.
- Verified by: extracted the 2024 Topical Variable List text and confirmed the names and labels above. I did not download the data file. Check which items are asked in each year and age band before pooling.

### 2. UCLA CNP "LA5c" (OpenNeuro ds000030), adults 21-50
- URL: https://openneuro.org/datasets/ds000030 ; licence CC0 (read from dataset_description.json).
- N: 273 (about 138 controls, 58 schizophrenia, 49 bipolar, 45 ADHD). The participants file lists a diagnosis column.
- ADHD: acds_adult.tsv holds item-level adult ADHD clinical scale items plus adult_attention and adult_hyperactivityseverity, so the two dimensions are separable. asrs.tsv holds only the 6 screener items.
- Emotion: no DERS or ERQ. Closest proxies are item-level mpq (the item file has a total score; I did not map scales to items), Hopkins SCL-style items (includes interpersonal sensitivity), Chapman hypomanic and other scales, ymrs, bipolar_ii. Weak for lability or irritability.
- Depression/anxiety: hamilton.tsv (item-level), hopkins.tsv (anxiety and global severity columns).
- Cognitive: cpt, stopsignal, stroop, taskswitch, dkefs, wais, wms, discounting, plus fMRI.
- Item-level: yes. Caveat: ADHD participants were screened for current mood or anxiety disorder and the sample is small. Treat it as a pilot or proof-of-method set.
- Verified by: listed the phenotype files via the OpenNeuro GraphQL API, read column headers of asrs, acds_adult, hamilton, hopkins, mpq and cpt, and read participants.tsv and the licence. I did not read the .json item labels.

### 3. HBN-EEG releases on OpenNeuro (example ds005505), ages 5-21
- URL: https://openneuro.org/datasets/ds005505 (and sibling releases on NEMAR) ; licence CC-BY-SA 4.0.
- N: more than 3,000 across releases (from earlier audit; release 1 alone not counted here).
- Open measures in participants.tsv: p_factor, attention, internalizing and externalizing factor scores. No raw diagnosis, no items.
- Emotion proxy: externalizing (anger and aggression load here, but this is not irritability specifically).
- Depression/anxiety: internalizing factor only (not separable).
- Cognitive: contrastChangeDetection, surroundSupp, seqLearning and symbolSearch EEG tasks. Reaction times are in the event files.
- Item-level: no. The full phenotype (CBCL items, ARI, SDQ, diagnoses) is behind the HBN DUA (see audit/data_sources.md). Useful for the cognitive and attention route, weak for emotion.
- Verified by: read participants.tsv header and first row, the licence, and the participants.json descriptions.

### 4. NHIS Sample Child (CDC/NCHS, public domain), ages 2-17
- URL: https://ftp.cdc.gov/Pub/Health_Statistics/Nchs/Dataset_Documentation/NHIS/2023/Child-summary.pdf
- Access: public download, no registration. Annual releases are poolable.
- ADHD: ADHDEV_C (ever) and ADHDNW_C (current). No subscales.
- Emotion: BEHDFCNTR_C (difficulty controlling behaviour), BEHKBHYG_C (kick, bite or hit), BEHDFCHG_C (difficulty with changes in routine). BSC items ("fussy or irritable", "hard time calming down") exist but look like the baby checklist only.
- Depression/anxiety: DEPFREQ_C, ANXFREQ_C (frequency items).
- Cognitive: none. Item-level: yes (single items).
- Verified by: read the variable table in the 2023 summary PDF. I did not check which ages answer each item.

### 5. Zenodo 4537221 (request-only), 43 children with ADHD and controls
- URL: https://zenodo.org/record/4537221 ; licence not stated; access: Restricted, "available on reasonable request" via a form on the page. No institutional DUA is mentioned, so an independent researcher can realistically apply.
- ADHD: group (ADHD vs control), CPRS ADHD index (Conners Parent). No subscales.
- Emotion: CBCL syndrome T-scores plus a DysregulationProfile (AnxDep + Attention + Aggressive). The CBCL profile includes anxiety and depression, so it is not separable from them.
- Cognitive: computerised task with mean RT, SD of RT, commission and omission errors under positive, negative and neutral conditions, plus NIRS.
- Item-level: not stated. N is too small for factor or network models.
- Verified by: read the record's variable description only. Files not seen.

## Access-limited (separate list)
- ABCD, HBN phenotype (CBCL/ARI/SDQ/diagnoses): already in audit/data_sources.md. ABCD needs an institution plus signing official (not realistic alone). HBN DUA eligibility for individuals is unverified.
- NDA study 1454 (secondary analysis of a large child sample with latent classes of ADHD with irritability): surfaced in search only; NDA needs an NIH-recognised institution. I did not open the page. Treat as unverified.

## Looked at and rejected
- Mendeley cwrtd5tbd8 (ASRS inattentive and hyperactive items, RRS-10, RCTQ-13, DASS-21 depression and anxiety; CC BY-NC-ND 4.0, DOI 10.17632/cwrtd5tbd8.1): no emotion regulation or irritability measure, and the Files list was empty on the page, so I could not confirm the data are downloadable or the N. Possibly useful for ADHD-depression-anxiety structure only.
- Brain, Body and Behaviour Dataset (bbbd.pythonanywhere.com; Zenodo 19241964; CC BY 4.0): item-level ASRS and digit span, but no emotion, depression or anxiety questionnaires.
- Albesisi and Overton 2023 (ASRS + DERS, N=1074): I found no data link and no depression or anxiety measure in the paper.
- Procrastination study (PMC13033046; ASRS, ERQ, K6; N=640): OSF link is a preregistration only. No data-availability statement found.
- PsyArXiv 5kbg2 (ASRS + ERQ, N=294, adults): page content would not load, so I could not check the data, depression/anxiety measures or licence. Worth a manual look.
- Figshare ADHD foster-children set (N=102, 2019, CC BY 4.0): search snippet only, variables unchecked.

## Searches that returned nothing usable
OSF, Dryad and Zenodo searches for ADHD with DERS, ASRS or irritability found no open, item-level dataset with ADHD + emotion regulation + depression/anxiety. Kaggle, Add Health, Generation R and MCS were not checked in this pass.

## Recommendation
Use NSCH (and NHIS) for the large-N emotion-versus-ADHD-versus-depression/anxiety analysis, using single items and the diagnosis flags. Use ds000030 for the item-level adult ADHD plus cognitive route, accepting weak emotion measures. For a proper factor or network model with DERS or ARI items, an open dataset does not seem to exist, so plan on either a new online survey (Prolific, ASRS plus DERS plus PHQ-9 and GAD-7) or an academic co-signer for HBN.
