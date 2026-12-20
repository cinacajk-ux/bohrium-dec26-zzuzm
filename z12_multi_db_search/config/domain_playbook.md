# Domain Playbook — z12_multi_db_search (challenge-5c918ff0)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Adapt Boolean syntax per database (PubMed/Scopus/WoS/arXiv)
- Deduplicate by DOI/PMID/normalized title and log counts
- Report exact date cutoff

## Edge-Case & Anti-Over-Edit Guardrails
- Records missing DOI requiring fuzzy title+year matching
- Preprint vs published version duplicates
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
