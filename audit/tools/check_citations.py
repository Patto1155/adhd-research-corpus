"""Check every PMID cited in the corpus against PubMed.
Usage: python3 audit/tools/check_citations.py <corpus_root> [missing_out.json] > audit/citations.json
For each reference line carrying a PMID: does it resolve, and do year, DOI and title words match?"""
import sys, re, json, glob, time, urllib.request, difflib
root = sys.argv[1]
def clean_doi(d):
    d = d.rstrip(".,;")
    while d.endswith(")") and d.count(")") > d.count("("): d = d[:-1]
    return d.rstrip(".,;").lower()
refs = []
for f in sorted(glob.glob(f"{root}/[0-9]*/*.md")):
    page = f[len(root)+1:]
    for line in open(f, encoding="utf-8"):
        for pmid in re.findall(r"PMID[: ]*(\d{6,9})", line):
            m = re.search(r"\.\s+([^.*]{15,}?[.?])\s", line)  # first sentence after authors = title
            refs.append(dict(page=page, pmid=pmid, line=line.strip()[:400],
                year=(re.findall(r"\*\.?\s*((?:19|20)\d\d)\b", line) or [None])[0],  # year right after *Journal*
                dois=[clean_doi(d) for d in re.findall(r"10\.\d{4,9}/\S+", line)],
                title=m.group(1) if m else None))
ids = sorted({r["pmid"] for r in refs}); meta = {}
for i in range(0, len(ids), 50):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(ids[i:i+50])
    for attempt in range(6):  # NCBI rate-limits and returns 429/500 under load
        try: meta.update(json.load(urllib.request.urlopen(url, timeout=60))["result"]); break
        except Exception: time.sleep(2 ** attempt)
    else: sys.exit(f"PubMed unreachable for batch starting {ids[i]}")
    time.sleep(1)
def norm(s): return re.sub(r"[^a-z0-9 ]", "", (s or "").lower())
out = []
for r in refs:
    m = meta.get(r["pmid"]) or {}
    issues = []
    if not m or "error" in m: issues.append("pmid_not_found")
    else:
        pt = m.get("title", ""); pyear = (m.get("pubdate") or "")[:4]
        pdoi = next((a["value"] for a in m.get("articleids", []) if a["idtype"] == "doi"), None)
        tw = [w for w in norm(pt).split() if len(w) > 3]; lw = set(norm(r["line"]).split())
        sim = sum(w in lw for w in tw) / len(tw) if tw else None  # share of PubMed title words present in the reference line
        if sim is not None and sim < 0.5: issues.append("title_mismatch")
        multi = len(re.findall(r"PMID", r["line"])) > 1  # one reference listing several editions: year/DOI belong to one of them
        if not multi and r["year"] and pyear and abs(int(r["year"]) - int(pyear)) > 1: issues.append("year_mismatch")
        if r["dois"] and pdoi and pdoi.lower() not in r["dois"] and not multi: issues.append("doi_mismatch")
        r.update(pubmed_title=pt, pubmed_year=pyear, pubmed_doi=pdoi, pubmed_journal=m.get("source"),
                 pubtypes=m.get("pubtype"), title_similarity=round(sim, 2) if sim is not None else None)
    r["issues"] = issues; out.append(r)
json.dump(dict(checked=len(out), unique_pmids=len(ids), flagged=sum(1 for r in out if r["issues"]), refs=out), sys.stdout, indent=1, ensure_ascii=False)

# Second pass: numbered reference lines with no PMID. Try to find one from the DOI.
missing = []
for f in sorted(glob.glob(f"{root}/[0-9]*/*.md")):
    for line in open(f, encoding="utf-8"):
        if re.match(r"\d+\. \S", line) and "*" in line and "PMID" not in line:
            dois = [clean_doi(d) for d in re.findall(r"10\.\d{4,9}/\S+", line)]
            found = None
            if dois:
                q = urllib.request.quote(dois[0] + "[aid]")
                for attempt in range(5):
                    try:
                        found = json.load(urllib.request.urlopen(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term={q}", timeout=30))["esearchresult"]["idlist"]; break
                    except Exception: time.sleep(2 ** attempt)
                time.sleep(0.5)
            missing.append(dict(page=f[len(root)+1:], line=line.strip()[:300], doi=dois[0] if dois else None,
                pmid_from_doi=(found or [None])[0],
                kind="non_pubmed_source" if not dois else ("pmid_available" if found else "doi_not_in_pubmed")))
json.dump(missing, open(sys.argv[2], "w"), indent=1, ensure_ascii=False) if len(sys.argv) > 2 else None
