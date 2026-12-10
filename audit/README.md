# Audit data: cleaning, organising, collecting

Machine-readable inputs for the next review pass. Built 2026-12-10 from branch `ccr-0fb29db4-vtryjt` (commit ca59978); nothing here edits or judges the reader pages.

| File | What it holds | Size |
|---|---|---|
| `claims/*.json` | Per page: reference list and every checkable claim (text, numbers, population, cited refs/PMIDs, evidence label, hedge) | 45 pages |
| `claims_all.json` | All claims merged | 1501 claims |
| `citations.json` | Every cited PMID checked against PubMed (exists, title, year, DOI) | 379 refs, 293 PMIDs, 2 flagged |
| `citations_missing_pmid.json` | Numbered references with no PMID, with a PMID looked up from the DOI where one exists | 87 refs |
| `consistency.json` | Cross-page and within-page conflicts in the corpus's own figures | 25 items (2 high, 11 medium, 12 low) |
| `candidates/*.json`, `candidates_all.json` | Uncited PubMed papers relevant to each page, PMIDs verified | 174 entries, 152 unique |
| `known_pmids.txt` | PMIDs already cited anywhere in the corpus | |
| `tools/check_citations.py` | Re-runs the citation check (no LLM) | |

## Headline numbers
- 790 of 1501 claims carry a number; 418 claims have no citation at all.
- All cited PMIDs resolve. Two minor issues: Young 2020 cited with a paraphrased title (women-and-girls), Storebø 2023/2025 editions merged in one reference.
- 48 references lack a PMID that PubMed has; 24 are guidelines, DSM, regulator notices and similar.
- Unresolved `CHECK` comments remain in source pages (emotions-and-rejection 24-50% figure, genes SNP heritability, hard-statistics, pregnancy, lifestyle).

## How this was made, and its limits
- Claim extraction: one small model per section. Claims were taken verbatim, but where a sentence cites several references, the evidence label is the first one's. Summary tables and the glossary's plain definitions were not extracted.
- Citation check: deterministic script against NCBI E-utilities.
- Consistency: one mid-size model, keyword-bucketed. Not exhaustive. The two high-severity items were checked by hand against the pages.
- Candidates: four mid-size model agents searching PubMed, reading abstracts only. Every PMID re-verified by script (exists, title matches, not already cited). `relation` and `key_finding` are model-written: confirm against the abstract before using.
