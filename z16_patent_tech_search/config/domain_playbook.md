# Domain Playbook — z16_patent_tech_search (challenge-ad3e9357)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Map technical features to IPC/CPC classification codes
- Build claim-element prior-art overlap matrix
- Preserve exact patent publication numbers

## Edge-Case & Anti-Over-Edit Guardrails
- Patent family duplicates across jurisdictions
- Expired vs active legal status
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
