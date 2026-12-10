import os, pytest, pipeline as P
H = os.path.dirname(__file__)
STATS = open(os.path.join(H, "fixtures/lh.aparc.DKTatlas.mapped.stats")).read()

def test_parse_values_and_names():
    r = P.parse_aparc_stats(STATS, "lh")
    assert r["L_rostralmiddlefrontal_area"] == 6620.0
    assert r["L_superiorfrontal_thickness"] == pytest.approx(2.780)
    assert len(r) == 6

def test_parse_rh_prefix():
    assert all(k.startswith("R_") for k in P.parse_aparc_stats(STATS, "rh"))

def test_parse_rejects_headerless():
    with pytest.raises(ValueError):
        P.parse_aparc_stats("superiorfrontal 1 2 3 4\n", "lh")

def test_parse_rejects_empty():
    with pytest.raises(ValueError):
        P.parse_aparc_stats("# ColHeaders StructName SurfArea ThickAvg\n", "lh")

def test_names_match_child_columns():
    import csv
    child = next(csv.reader(open(os.path.join(H, "../../analysis/zscores.csv"))))
    child = [c for c in child if c.endswith(("_area", "_thickness"))]
    r = P.parse_aparc_stats(STATS, "lh")
    assert set(r) <= set(child)

def test_dkt_missing_regions_dropped():
    cols = ["L_bankssts_area", "L_frontalpole_thickness", "L_insula_area"]
    assert P.comparable_columns(cols) == ["L_insula_area"]

def test_qc():
    cols = ["L_a_area", "L_a_thickness"]
    assert P.qc_ok({"L_a_area": 100, "L_a_thickness": 2.5}, cols)[0]
    assert not P.qc_ok({"L_a_area": 100}, cols)[0]
    assert not P.qc_ok({"L_a_area": 100, "L_a_thickness": 7}, cols)[0]
    assert not P.qc_ok({"L_a_area": 0, "L_a_thickness": 2}, cols)[0]

def test_cmd_has_license_and_no_seg_only():
    c = P.fastsurfer_cmd("s1", "/in/x.nii.gz", "/out", "/lic.txt")
    assert "--fs_license" in c and "--seg_only" not in c and "--gpus" in c

def test_subject_id_sanitised():
    assert P.subject_id({"dataset": "UCLA ds/1", "subject": "70001"}) == "UCLA_ds_1_70001"

def test_queue_dedup_and_filter(tmp_path):
    q = tmp_path / "q.csv"
    q.write_text("dataset,subject,url\nA,1,u\nA,1,u\nB,2,v\n")
    assert len(P.read_queue(q)) == 2
    assert [r["subject"] for r in P.read_queue(q, {"B"})] == ["2"]

def test_estimate():
    e = P.estimate(290, parallel=8, usd_per_hour=0.4)
    assert e["hours"] == 37.5 and e["usd"] == 15.0
    with pytest.raises(ValueError):
        P.estimate(0)

def test_remote_script_shape():
    rows = [{"dataset": "D", "subject": str(i), "url": f"https://x/{i}.nii.gz"} for i in range(3)]
    s = P.remote_script(rows, parallel=2)
    assert s.count("docker run") == 3 and s.strip().endswith("wait") and "jobs -r" in s
    assert "rm -rf /work/out/D_0" in s
