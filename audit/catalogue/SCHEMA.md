# Evidence catalogue schema

Every observation, whatever its origin (a published study, our own analysis, a baseline comparison), is one record in `catalogue.jsonl`, one JSON object per line. Built by `build_catalogue.py` from the source files listed there; do not hand-edit the merged file.

## Record

```json
{
  "id": "EV-00001",
  "kind": "published_finding | own_analysis | guideline | regulatory",
  "title": "short plain statement of the observation",
  "finding": "one or two sentences with the numbers",
  "source": {"type": "pubmed | dataset | guideline | other",
             "pmid": "", "doi": "", "first_author": "", "year": 0, "journal": "",
             "paper_title": "exact title", "dataset": "", "url": ""},
  "design": "meta_analysis | umbrella_review | systematic_review | rct | cohort | registry | case_control | cross_sectional | twin | gwas | imaging | experimental | narrative_review | guideline | own_analysis | other",
  "design_detail": "e.g. meta-analysis of 34 studies, N=12,000",
  "population": {"group": "ADHD vs control | ADHD only | general population | ...",
                 "age_bands": ["child_5_12", "adolescent_13_17", "young_adult_18_25", "adult_26_64", "older_65_plus"],
                 "n": null, "setting": ""},
  "domain": ["sleep", "attention", "inhibition", "working_memory", "reward", "arousal", "brain_structure", "genetics", "neuropharmacology", "course", "comorbidity", "environment", "treatment", "outcomes", "classification"],
  "measure": "outcome measured",
  "comparison": "what is compared with what",
  "effect": {"metric": "d | g | SMD | OR | RR | HR | IRR | r | percent | h2 | other",
             "value": null, "ci": [null, null], "p": null,
             "direction": "higher_in_adhd | lower_in_adhd | improves | worsens | no_difference | mixed | n/a"},
  "overlap_pct": null,
  "grade": "Strong | Moderate | Limited | Contested | Guideline",
  "hypotheses": {"supports": ["H-ids"], "undercuts": ["H-ids"]},
  "cited_on_pages": ["NN-folder/page.md"],
  "verification": {"pmid_resolved": false, "title_matches": false, "abstract_read": false, "by": "agent|script|editor"},
  "notes": "caveats, limits",
  "origin_file": "file this record was built from"
}
```

## Rules
- Numbers come only from the abstract, the paper, or our own code output. Never from memory.
- `grade` uses the site's five labels. Our own analyses are at most **Limited** until replicated.
- `overlap_pct` is filled for standardised mean differences: 2·Φ(−|d|/2)·100.
- Age bands: tag every band the sample covers.
- Hypothesis ids (H-...) are defined in `audit/theory/hypotheses.json`.
