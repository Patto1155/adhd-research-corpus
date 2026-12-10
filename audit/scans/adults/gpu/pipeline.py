"""FastSurfer rental pipeline: pure helpers (tested locally) + a remote runner.
Goal: cortical thickness and surface area for the adult (UCLA) scans, matching the child analysis columns.
Remote: a vast.ai box runs deepmi/fastsurfer (GPU for segmentation, CPU for surfaces), N scans in parallel.
Nothing here starts a rental; launch is a separate, manual step."""
import csv, math, re, shlex

IMAGE = "deepmi/fastsurfer:gpu-v2.4.2"
# Desikan regions in the child analysis that FastSurfer's DKT atlas does NOT have (DKT dropped them).
DKT_MISSING = {"bankssts", "frontalpole", "temporalpole"}

def read_queue(path, datasets=None):
    rows = list(csv.DictReader(open(path)))
    if datasets:
        rows = [r for r in rows if r["dataset"] in datasets]
    seen, out = set(), []
    for r in rows:
        k = (r["dataset"], r["subject"])
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out

def subject_id(row):
    return re.sub(r"[^A-Za-z0-9_-]", "_", f'{row["dataset"]}_{row["subject"]}')

def fastsurfer_cmd(sid, t1, out_dir, license_path, threads=4, seg_only=False):
    cmd = ["docker", "run", "--gpus", "all", "--rm", "--user", "root",
           "-v", f"{out_dir}:/out", "-v", f"{t1}:/in/t1.nii.gz:ro",
           "-v", f"{license_path}:/fs/license.txt:ro", IMAGE,
           "--t1", "/in/t1.nii.gz", "--sid", sid, "--sd", "/out",
           "--fs_license", "/fs/license.txt", "--threads", str(threads), "--3T"]
    if seg_only:
        cmd.append("--seg_only")
    return cmd

def parse_aparc_stats(text, hemi):
    """Parse a FreeSurfer aparc*.stats table -> {'L_<region>_area': mm2, 'L_<region>_thickness': mm}."""
    pre = {"lh": "L_", "rh": "R_"}[hemi]
    cols, out = None, {}
    for line in text.splitlines():
        if line.startswith("# ColHeaders"):
            cols = line.split()[2:]
            continue
        if not line.strip() or line.startswith("#"):
            continue
        if cols is None:
            raise ValueError("stats file has no ColHeaders line")
        v = dict(zip(cols, line.split()))
        name = v["StructName"]
        out[f"{pre}{name}_area"] = float(v["SurfArea"])
        out[f"{pre}{name}_thickness"] = float(v["ThickAvg"])
    if not out:
        raise ValueError("no regions parsed")
    return out

def comparable_columns(child_cols):
    """Child-analysis columns that a DKT run can reproduce."""
    return [c for c in child_cols if c.split("_")[1] not in DKT_MISSING]

def qc_ok(rec, child_cols):
    """Reject runs with missing regions or physiologically implausible values."""
    need = comparable_columns(child_cols)
    if any(c not in rec for c in need):
        return False, "missing regions"
    th = [rec[c] for c in need if c.endswith("_thickness")]
    ar = [rec[c] for c in need if c.endswith("_area")]
    if not all(1.0 <= t <= 5.0 for t in th):
        return False, "thickness out of 1-5 mm"
    if not all(a > 0 for a in ar):
        return False, "non-positive area"
    return True, ""

def estimate(n_scans, min_per_scan_surf=60, parallel=8, usd_per_hour=0.40, overhead_h=0.5):
    """Wall hours and cost. Surface reconstruction is CPU-bound (~60 min/scan) even on a GPU box."""
    if n_scans <= 0 or parallel <= 0:
        raise ValueError("n_scans and parallel must be positive")
    hours = math.ceil(n_scans / parallel) * min_per_scan_surf / 60 + overhead_h
    return {"hours": round(hours, 2), "usd": round(hours * usd_per_hour, 2)}

def remote_script(rows, license_path="/root/license.txt", parallel=8):
    """Bash run on the rental: download each T1, run FastSurfer, keep only stats files."""
    lines = ["set -u", "mkdir -p /work/in /work/out /work/keep"]
    for r in rows:
        sid = subject_id(r)
        t1 = f"/work/in/{sid}.nii.gz"
        run = " ".join(shlex.quote(x) for x in fastsurfer_cmd(sid, t1, "/work/out", license_path))
        keep = f"mkdir -p /work/keep/{sid} && cp /work/out/{sid}/stats/*.stats /work/keep/{sid}/ && rm -rf /work/out/{sid} {t1}"
        lines.append(f"( curl -sSf -m 300 -o {t1} {shlex.quote(r['url'])} && {run} > /work/keep/{sid}.log 2>&1 && {keep} || echo FAIL {sid} >> /work/fail.txt ) &")
        lines.append(f"while [ $(jobs -r | wc -l) -ge {parallel} ]; do sleep 5; done")
    lines.append("wait")
    return "\n".join(lines) + "\n"
