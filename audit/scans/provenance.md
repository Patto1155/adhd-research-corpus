# Provenance for /home/user/scans_raw/merged_long.csv
Built by /home/user/adhd-research-corpus/audit/scans/build_merged.py (no statistics computed). 813 rows: ADHD-200 684, Penn LEAD ses-1 129.

## ADHD200 (fs_version FS5.3)
- Phenotype: s3://fcp-indi/data/Projects/ADHD200/RawData/*_phenotypic.csv (local adhd200/pheno/). Join key: "ScanDir ID" (or "ID" in TestRelease files) = int(FS dir name).
  - age <- Age; sex <- Gender (1=M, 0=F); site <- Site code (1 Peking,2 Brown,3 KKI,4 NeuroIMAGE,5 NYU,6 OHSU,7 Pittsburgh,8 WashU; matches file names); diagnosis/adhd_subtype <- DX (0 control; 1 combined; 2 hyperactive-impulsive; 3 inattentive); 'pending' (Brown) dropped; inattentive_score <- Inattentive; hyperactive_score <- Hyper/Impulsive; score_scale <- code from "ADHD Measure" (code meaning not verified; scales differ by site). -999 and N/A -> NaN.
- Brain: s3://fcp-indi/data/Projects/ADHD200/surfaces/freesurfer/5.3/<id>/stats/
  - aseg_*_vol, BrainSegVol, eTIV <- aseg.stats (volume column; "# Measure EstimatedTotalIntraCranialVol")
  - L_*/R_<region>_thickness (ThickAvg) and _area (SurfArea, mm2) <- lh.aparc.stats / rh.aparc.stats (Desikan-Killiany; unknown, corpuscallosum dropped)
- 256 FS subjects have no phenotype file in S3 (WashU, Peking_2/3, some NYU) and are excluded.

## PennLEAD_ds007116 (session ses-1 only)
- s3://openneuro.org/ds007116/participants.tsv: age <- age_months/12; sex; diagnosis <- study_group (ADHD->ADHD, TD/NC->control, PRO/CHR->other; PRO/CHR kept as 'other' even if dx_adhd=1). site fixed 'Penn'.
- phenotype/eswan_adhd.tsv (ses-1): inattentive_score <- eswan_adhd_inattention_total; hyperactive_score <- eswan_adhd_hyperactivity_impulsivity_total (items -3..3; direction unverified).
- derivatives/freesurfer-post/<sub>/<sub>_ses-1_seg-aparc_surfacestats.tsv: thickness <- thickavg, area <- surfarea (hemisphere lh/rh -> L/R)
- ..._seg-FreeSurfer_morph.tsv: aseg_*_vol <- volume_mm3 (block repeated 7x in file; deduplicated by name)
- ..._desc-FreeSurfer_qc.tsv: eTIV <- estimatedtotalintracranialvol_etiv; BrainSegVol <- brainseg_brainsegvol.

## Not merged
- HBN: FS 6.0 stats in /home/user/scans_raw/hbn/fs (223 subjects), but diagnosis/age only in password-protected HBN_phenotypic_R11.7z (DUA).
- UCLA CNP ds000030: phenotype in /home/user/scans_raw/ucla/; no FreeSurfer derivatives available.

## Caveats
Different FreeSurfer versions (5.3 vs later) and scanners/sites: harmonisation needed. No FreeSurfer QC filtering applied. aseg structure naming normalised (Thalamus-Proper -> Thalamus).
