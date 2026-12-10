"""Merge every evidence source into one uniform catalogue (schema: SCHEMA.md).
Run from repo root: python3 audit/catalogue/build_catalogue.py
Sources: page references (audit/claims), theory maps, baselines, neuropharmacology,
uncited-research candidates, and our own analyses. PMIDs are re-verified against PubMed."""
import json, glob, os, re, math, time, urllib.request
A = "audit"
def load(p, d=None):
    return json.load(open(p)) if os.path.exists(p) else d

def design_of(text):
    t = (text or "").lower()
    for k, v in [("umbrella", "umbrella_review"), ("network meta", "meta_analysis"), ("meta-anal", "meta_analysis"),
                 ("systematic review", "systematic_review"), ("randomi", "rct"), ("trial", "rct"), ("gwas", "gwas"),
                 ("genome-wide", "gwas"), ("twin", "twin"), ("registry", "registry"), ("register", "registry"),
                 ("cohort", "cohort"), ("case-control", "case_control"), ("pet", "imaging"), ("mri", "imaging"),
                 ("cross-sectional", "cross_sectional"), ("guideline", "guideline"), ("narrative", "narrative_review"),
                 ("review", "narrative_review"), ("experiment", "experimental")]:
        if k in t: return v
    return "other"

def bands(text):
    t = (text or "").lower(); b = []
    if re.search(r"child|paediatric|pediatric|school", t): b.append("child_5_12")
    if re.search(r"adolesc|teen|youth|young people", t): b.append("adolescent_13_17")
    if re.search(r"young adult|college|student", t): b.append("young_adult_18_25")
    if re.search(r"\badult", t): b.append("adult_26_64")
    if re.search(r"older|elderly|aged 50|over 50|65", t): b.append("older_65_plus")
    return b

def overlap(metric, v):
    if v is None or (metric or "").lower() not in ("d", "g", "smd", "es", "hedges g", "cohen d"): return None
    return round(200 * 0.5 * math.erfc(abs(v) / 2 / math.sqrt(2)), 1)

def rec(**k):
    r = {"id": None, "kind": "published_finding", "title": "", "finding": "",
         "source": {"type": "pubmed", "pmid": "", "doi": "", "first_author": "", "year": None, "journal": "", "paper_title": "", "dataset": "", "url": ""},
         "design": "other", "design_detail": "", "population": {"group": "", "age_bands": [], "n": None, "setting": ""},
         "domain": [], "measure": "", "comparison": "", "effect": {"metric": None, "value": None, "ci": [None, None], "p": None, "direction": "n/a"},
         "overlap_pct": None, "grade": None, "hypotheses": {"supports": [], "undercuts": []}, "cited_on_pages": [],
         "verification": {"pmid_resolved": False, "title_matches": False, "abstract_read": False, "by": "agent"}, "notes": "", "origin_file": ""}
    for key, val in k.items():
        if isinstance(val, dict) and isinstance(r.get(key), dict): r[key].update(val)
        else: r[key] = val
    return r

R = []
# 1. References cited on the site's pages, with the claims that cite them
claims = load(f"{A}/claims_all.json", [])
for f in sorted(glob.glob(f"{A}/claims/*.json")):
    d = json.load(open(f)); page = d["page"]
    for ref in d.get("references", []):
        cit = [c["text"] for c in d.get("claims", []) if ref.get("n") in (c.get("ref_numbers") or [])]
        R.append(rec(title=(cit[0][:140] if cit else ref.get("title", "")), finding=" | ".join(cit[:3]),
            source={"type": "pubmed" if ref.get("pmid") else "other", "pmid": str(ref.get("pmid") or ""), "doi": ref.get("doi") or "",
                    "first_author": (ref.get("authors") or "").split(",")[0], "year": ref.get("year"), "journal": ref.get("journal") or "",
                    "paper_title": ref.get("title") or ""},
            design=design_of((ref.get("label_note") or "") + " " + (ref.get("title") or "")), design_detail=ref.get("label_note") or "",
            population={"age_bands": bands(ref.get("title"))}, grade=ref.get("evidence_label"), cited_on_pages=[page],
            domain=[page.split("/")[0][3:]], origin_file=f, notes="extracted before the Dec 2026 fix pass; page text may have changed"))
# 2. Theory maps
for f in [f"{A}/theory/map_structure.json", f"{A}/theory/map_mechanisms.json"]:
    for s in (load(f, {}) or {}).get("strands", []):
        for x in s.get("findings", []):
            R.append(rec(title=x.get("supports", "")[:140], finding=x.get("finding", ""),
                source={"pmid": str(x.get("pmid", "")), "first_author": x.get("first_author", ""), "year": x.get("year"),
                        "journal": x.get("journal", ""), "paper_title": x.get("title", "")},
                design=design_of(x.get("design")), design_detail=x.get("design", ""), population={"age_bands": bands(x.get("finding", "") + x.get("title", ""))},
                domain=[s["strand"]], grade=None, verification={"abstract_read": True}, notes=f"strand verdict: {s.get('verdict')}", origin_file=f))
# 3. Baseline effect sizes
for x in load(f"{A}/theory/baselines.json", []):
    R.append(rec(title=f"{x['comparison']}: {x['outcome']}", finding=x.get("note", ""),
        source={"pmid": str(x.get("pmid") or ""), "first_author": x.get("first_author", ""), "year": x.get("year"), "paper_title": x.get("title", "")},
        design="meta_analysis" if x.get("n_studies") else design_of(x.get("note")), design_detail=f"{x.get('n_studies')} studies, N={x.get('n_participants')}",
        population={"group": x.get("population", ""), "age_bands": bands(x.get("population", "") + x.get("comparison", "")), "n": x.get("n_participants")},
        domain=[x.get("domain")], measure=x.get("outcome", ""), comparison=x.get("comparison", ""),
        effect={"metric": x.get("metric"), "value": x.get("value"), "ci": x.get("ci") or [None, None]},
        overlap_pct=x.get("overlap_pct") or overlap(x.get("metric"), x.get("value")), verification={"abstract_read": True},
        notes=x.get("comparable", ""), origin_file=f"{A}/theory/baselines.json"))
# 4. Records already in schema form (neuropharmacology, own analyses)
for f in [f"{A}/theory/neuropharm.json", f"{A}/theory/psych_theories.json"] + sorted(glob.glob(f"{A}/scans/analysis/observations*.json")) + sorted(glob.glob(f"{A}/hyperaktiv/observations*.json")):
    for x in load(f, []) or []:
        r = rec(); [r.update({k: v}) if not isinstance(v, dict) else r[k].update(v) for k, v in x.items() if k in r]
        r["origin_file"] = f
        if r["overlap_pct"] is None: r["overlap_pct"] = overlap(r["effect"].get("metric"), r["effect"].get("value"))
        R.append(r)
# 5. Uncited candidates (collected, not yet on pages unless integrated)
for x in load(f"{A}/candidates_all.json", []):
    R.append(rec(title=x.get("topic", "")[:140], finding=x.get("key_finding", ""),
        source={"pmid": str(x["pmid"]), "doi": x.get("doi", ""), "first_author": x.get("first_author", ""), "year": x.get("year"),
                "journal": x.get("journal", ""), "paper_title": x.get("title", "")},
        design=design_of(x.get("design")), design_detail=x.get("design", ""), population={"age_bands": bands(x.get("key_finding", "") + x.get("title", ""))},
        domain=[x["page"].split("/")[0][3:]], notes=f"candidate for {x['page']} ({x.get('relation')}): {x.get('why', '')}", origin_file=f"{A}/candidates_all.json"))

# Re-verify every PMID against PubMed
ids = sorted({r["source"]["pmid"] for r in R if r["source"]["pmid"].isdigit()}); meta = {}
for i in range(0, len(ids), 100):
    for a in range(6):
        try: meta.update(json.load(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(ids[i:i+100]), timeout=60))["result"]); break
        except Exception: time.sleep(2 ** a)
    time.sleep(1)
words = lambda s: {w for w in re.sub(r"[^a-z0-9 ]", "", (s or "").lower()).split() if len(w) > 3}
pages_by_pmid = {}
for r in R:
    if r["cited_on_pages"]: pages_by_pmid.setdefault(r["source"]["pmid"], set()).update(r["cited_on_pages"])
for n, r in enumerate(R, 1):
    r["id"] = f"EV-{n:05d}"; p = r["source"]["pmid"]
    if p in meta and "error" not in meta[p]:
        m = meta[p]; pt = words(m.get("title"))
        r["verification"]["pmid_resolved"] = True
        r["verification"]["title_matches"] = bool(pt) and len(pt & words(r["source"]["paper_title"])) / len(pt) >= 0.6
        r["source"]["paper_title"] = r["source"]["paper_title"] or m.get("title", "")
        r["source"]["journal"] = r["source"]["journal"] or m.get("source", "")
        r["verification"]["by"] = "script"
    if p and p in pages_by_pmid: r["cited_on_pages"] = sorted(set(r["cited_on_pages"]) | pages_by_pmid[p])
# Attach hypothesis links (audit/theory/hypotheses.json; "OWN" = all own_analysis records)
H = load(f"{A}/theory/hypotheses.json", [])
for r in R:
    for h in H:
        for key in ("supports", "undercuts"):
            if r["source"]["pmid"] in h[key] or (r["kind"] == "own_analysis" and "OWN" in h[key]):
                if h["id"] not in r["hypotheses"][key]: r["hypotheses"][key].append(h["id"])
have = {r["source"]["pmid"] for r in R}
missing = sorted({p for h in H for k in ("supports", "undercuts") for p in h[k] if p != "OWN" and p not in have})
if missing: print("hypothesis PMIDs not in catalogue:", missing)
with open(f"{A}/catalogue/catalogue.jsonl", "w") as fh:
    for r in R: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
from collections import Counter
print(len(R), "records;", Counter(r["kind"] for r in R), "; origins", Counter(os.path.basename(r["origin_file"]) .split("__")[0] for r in R))
print("pmid unresolved:", sum(1 for r in R if r["source"]["pmid"] and not r["verification"]["pmid_resolved"]),
      "title mismatch:", sum(1 for r in R if r["verification"]["pmid_resolved"] and not r["verification"]["title_matches"]))
