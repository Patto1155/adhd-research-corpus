# ADHD data sources: access audit (checked 2026-12-10)

Method: official pages fetched via web tools on 2026-12-10; search-result summaries used where a page failed (marked "search-only"). Pages returning 503 on this date: HBN phenotypic page, HBN DUA PDF. Items not verified are flagged. No repo pages edited.

## Part A. Access procedures

### ABCD Study (current as of 2026-12-10)
- Distribution: NIH NBDC Data Hub, https://www.nbdc-datahub.org/ (compute-in-place, DEAP). NIMH Data Archive stopped accepting NEW or RENEWAL ABCD requests on 2025-06-02 (https://abcdstudy.org/scientists/data-sharing/). Current release: 7.0 (baseline to 7th follow-up, ages 9-17, WGS ~80%); 7.1 patch on NBDC homepage.
- Who can apply (https://www.nbdc-datahub.org/data-access-process): research need + association with an NIH-recognised institution holding an active Federalwide Assurance + approval of an institutional Signing Official (SO). Applicant, sub-applicants and SO need institutional emails from the same institution; Gmail-type domains generally blocked.
- Steps: NBDC account -> Data Use Certification (DUC; individual or group) -> SO signs via DocuSign -> Data Access Committee review (checks reasonableness vs DUC, not science) -> pass NBDC Responsible Data and Biospecimen Use Training (>=90%, unlimited tries, annual renewal). 250-word Research Data Use Statement. Access lasts 1 year; renewal needs a progress report. Data must sit on NIST SP 800-171 (or ISO 27001/27002) systems.
- Fees: none stated. Approval time: not published.
- BLOCKER for unaffiliated researcher: institution + FWA + SO + institutional email are mandatory. No independent-researcher route documented. NBDC FAQ is silent (contact nbdc@mail.nih.gov). A "non-NIST workflow" (compute inside NBDC, for institutions that cannot host NIST environments) was promised for Spring 2026, slipped to "Fall 2026" and was still "pending" on 2026-12-10; it does not remove the SO requirement as far as published.
- Workarounds: (1) collaborate with an academic who is a co-recipient (group DUC; trainees must be on group DUC; a recipient may appear on only one DUC); (2) ask an institution with an FWA to host you (visiting/adjunct/unpaid affiliate appointment); (3) use published ABCD summary results only; (4) email NBDC to ask directly.

### Healthy Brain Network (Child Mind Institute)
- Phenotypic/diagnostic data: HBN-dedicated LORIS instance (COINS no longer maintained since 2022). Page: https://fcon_1000.projects.nitrc.org/indi/cmi_healthy_brain_network/Phenotypic.html (503 on check date; content from search summary).
- Steps (search-only): complete and submit the HBN DUA (CMI Biobank template, 2024/2025 versions at .../File/DataUseAgreementTemplate2025.pdf; reportedly requires signed agreement + CV/biosketch) -> approval -> request LORIS account at data.healthybrainnetwork.org -> email access -> data dictionaries in LORIS under Tools > Document Repository.
- Whether an institution/signing official is required: NOT VERIFIED (DUA PDF returned 503). Template is described as an institutional-style agreement; check before assuming individuals qualify. Fees/time: unverified.
- Open pieces (no DUA): HBN-EEG (128-ch, >3,000 participants, ages 5-21, 6 tasks, on OpenNeuro/NEMAR, BIDS; psychopathology factors from CBCL; challenge site https://eeg2025.github.io/data); HBN actigraphy raw files in public S3 listing https://fcp-indi.s3.amazonaws.com/?prefix=data/Projects/HBN/Actigraphy/ (raw/NDAR*.csv.gz, no README or licence seen; keyed by NDAR IDs, so linking to diagnosis still needs the phenotypic DUA). Existing inventory already holds HBN FreeSurfer derivatives from the same bucket.
- Workaround: use open EEG + actigraphy now; seek an academic co-signer for LORIS phenotype.

## Part B. Other sources (ranked list in JSON; table summary)
Open today (verified by visiting): HYPERAKTIV (Simula/OSF), PGC ADHD GWAS 2023 summary stats (PGC page terms: non-commercial), NSCH 2016-2025 public files (Census), HBN actigraphy S3 listing, HBN-EEG on OpenNeuro/NEMAR (search-verified), OpenNeuro Booth-lab ADHD fMRI sets (search-verified, accession IDs not retrieved), ADHD-200 (already in inventory), IEEE DataPort EEG ADHD sets (free account), NHANES 2011-14 wrist accelerometer (search-verified; ADHD-specific item not verified).
Registration only: UK Data Service MCS (EUL, UK-based users, Safe Researcher Training; age-14 variables NOT verified).
Institution needed: UK Biobank (fee GBP 500 + VAT / 3 yrs RAP only; "bona fide researcher at institution" - independent status unclear), ALSPAC (sponsor institution signatory), NDA (MTA etc.; NIH-recognised institution + FWA), Vivli (an organisation must sign DUA), YODA (individual affiliation rule unclear; decision within 30 days), All of Us (see below).
Conflicting/uncertain: All of Us data-access page says access is "not only by researchers affiliated with institutions", but the registration page (2026-12-10) says currently limited to academic/healthcare/non-profit/government institutions with a signed DURA; treat as institutional until confirmed with aoudurasupport@vumc.org.
Not verified at all (no page fetched): Generation R, Add Health, PNC/dbGaP, ENIGMA-ADHD, IMAGEN, Nordic/Spanish registries, Kaggle, ClinicalStudyDataRequest, MTA public-use file specifics. Do not rely on these without checking.
