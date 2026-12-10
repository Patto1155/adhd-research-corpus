# Adult (and child-calibration) regional volumes with SynthSeg

No statistics were run. `volumes.csv` is the only analysis-ready output.

## Tool and version
- SynthSeg 2.0 (Billot et al.) as shipped in FreeSurfer 7.4.1 (`mri_synthseg`, official weights `synthseg_2.0.h5`, parcellation net inside the same model).
- Source: https://surfer.nmr.mgh.harvard.edu/pub/dist/freesurfer/7.4.1/freesurfer-linux-ubuntu22_amd64-7.4.1.tar.gz (9,484,461,482 bytes, gzip verified). Only `python/`, `bin/fspython`, `bin/mri_synthseg`, `models/synthseg*` were extracted to `/home/user/scans_raw/fs/freesurfer` (build stamp `freesurfer-linux-ubuntu22_x86_64-7.4.1-20230614-7eb8460`). Bundled Python 3.8, TensorFlow 2.12.0.
- Not usable from this container: github.com (HTTP 403 from the proxy, so BBillot/SynthSeg repo and its LFS weights), the UCL SharePoint weights link (404), FastSurfer weights host (rgw.cs.uni-tuebingen.de unreachable). FastSurfer fallback was therefore not needed or tried. HuggingFace has third-party SynthSeg conversions; not used (provenance).
- `--robust` NOT used (memory, see below). `--fast` not used.

## Command (per scan, see `run_synthseg.py`)
```
export FREESURFER_HOME=/home/user/scans_raw/fs/freesurfer MALLOC_ARENA_MAX=2
$FREESURFER_HOME/bin/fspython $FREESURFER_HOME/python/scripts/mri_synthseg \
  --i box.nii.gz --o seg.nii.gz --parc --vol vol.csv --qc qc.csv --threads 4 --cpu --crop 160 192 160
```
Run: `cd /home/user/adhd-research-corpus/audit/scans/adults && nohup python3 -I run_synthseg.py > progress.log 2>&1 &` (resumable; skips scans already in `results.jsonl`), then `python3 -I build_volumes.py`.

## Deviation from stock SynthSeg: cropped, brain-centred window (important)
Stock SynthSeg (192^3 window, `--parc`, CPU) peaks at about 13-14 GB RAM; this container's cgroup limit is 14.3 GB and the process was OOM-killed on every try (also with `--threads 1`, and without `--parc`). Hence `--crop 160 192 160` (peak about 12-13 GB, 45-60 s/scan). A fixed centred crop cut off the frontal lobe, so before each run the script:
1. resamples the T1 to 1 mm RAS (`nibabel.processing.resample_to_output`, linear), so SynthSeg's own resampling is a no-op;
2. estimates the brain centre (head-mask bbox centre in LR/AP; vertex minus 82 mm in SI), cuts a 192x224x192 box around it;
3. runs SynthSeg, then checks that cerebral WM, cortex/parcels and cerebellum labels lie >= 2 voxels inside the 160x192x160 window; if not, re-centres on their bbox and re-runs (max 3 passes; 55 of 286 scans needed more than one pass).
Brain-stem and extracerebral CSF are NOT part of the fit test because SynthSeg labels them down into the cervical canal, so their lower end depends on the window. Consequences: `vol_brain_stem`, `vol_csf` and `total_intracranial_volume_mm3` are mildly window/FOV dependent; `brainstem_clipped` is True where the brain-stem label touches the window edge (18 scans among those run after the criterion was added; the first 30 UCLA scans were run under a stricter test and have no flag). Treat TIV as approximate and do not mix it with FreeSurfer eTIV without checking.
Interpolation: child scans have 1.33x1x1 mm (40), 1.1x1x1 mm (40) and one 1x0.71x0.71 mm native voxels, resampled to 1 mm by me.

## Cohorts (counts in `volumes.csv`)
| dataset | group | N |
|---|---|---|
| UCLA CNP ds000030 (adults 21-50) | ADHD | 41 (of 43; 2 lack a T1w) |
| UCLA CNP ds000030 | control | 125 (all with T1w; the first 41 queued are age/sex-matched to ADHD, the rest follow) |
| ADHD-200 child calibration (KKI, NYU, OHSU; 20 ADHD + 20 control per site, random seed 1, T1 `run-1`, one per subject) | ADHD / control | 60 / 60 |
Schizophrenia and bipolar excluded. T1w from `https://s3.amazonaws.com/openneuro.org/ds000030/sub-XXXXX/anat/sub-XXXXX_T1w.nii.gz` and `https://fcp-indi.s3.amazonaws.com/data/Projects/ADHD200/RawDataBIDS/<site>/sub-*/ses-1/anat/*_T1w.nii.gz`. Child subject IDs match `merged_long.csv` (`subject`, `site`) for calibration against its FreeSurfer values; `child_subset.csv` lists the selection.
ADHD scores: UCLA `asrs_score`, `asrs_exclusionscore`, `asrs_flag` (from `asrs.tsv`; ADHD-200 rows NaN); ADHD-200 `inattentive_score`, `hyperactive_score` from `merged_long.csv` (UCLA rows NaN). Note the UCLA `adhd.tsv` file only has control screening items and was not used.

## Columns of `volumes.csv`
dataset, subject, site, age, sex, diagnosis, asrs_*, inattentive_score, hyperactive_score, tool, version, 8 SynthSeg QC scores (`qc_*`), `qc_min`, `qc_flag_lt_0.65`, `window_fit_ok`, `brainstem_clipped`, `seg_seconds`, `total_intracranial_volume_mm3`, then `vol_*` (mm^3): 32 subcortical/ventricle/etc. structures and 68 cortical parcels (`vol_ctx_lh_*`, `vol_ctx_rh_*`, Desikan-Killiany). `seg_seconds` is the whole SynthSeg step including re-runs.

## Timings
Total wall time about 6 h 55 min (05:25-12:19 UTC, including about 40 min lost to the design iterations above). Per scan: median about 64 s, mean 73 s (UCLA) / 83 s (ADHD-200); single pass 45-60 s early in the run, slower later (shared CPU), 2-3 pass scans 95-290 s. Download 1-2 s/scan. Each NIfTI and segmentation was deleted after processing (`/home/user/scans_raw/work/run` is empty between scans); the FreeSurfer subset (7.4 GB) and tarball (9.5 GB) remain under `/home/user/scans_raw/fs/`.

## QC and failures
- SynthSeg QC < 0.65: none. Lowest `qc_min`: UCLA 0.681, ADHD-200 0.656 (close to threshold; flagged column is `qc_flag_lt_0.65`).
- `window_fit_ok == False` (labels within 2 voxels of the window edge, possible truncation): 2 scans, UCLA 10340 and ADHD-200 2620872. Exclude or re-check.
- Final failures: 0 (`failures.jsonl` absent). 26 OOM kills were retried automatically (`n_oom_retries` in `results.jsonl`). `progress_run1_aborted.log` is the first aborted run (fixed centre, discarded).
- Earlier aborted attempts (fixed centred crop, then brain-stem included in the fit test) were discarded; 30 UCLA results kept from the second iteration passed the stricter test.

## Caveats
- The repo's git history already contains an intermediate copy of some of these files (commit 15698b7, made by another session, not by this run); nothing here was committed or staged by this run.
- Not validated against FreeSurfer yet; SynthSeg volumes are not interchangeable with `aseg`/`aparc` values, which is the point of running the child subset through the same tool.
