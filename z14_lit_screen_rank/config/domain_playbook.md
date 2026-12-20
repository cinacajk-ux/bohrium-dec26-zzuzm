# Domain Playbook — z14_lit_screen_rank (challenge-2dd1f64c)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Apply explicit inclusion/exclusion criteria deterministically
- Record exclusion reason code for every rejected record
- Rank included studies by relevance+rigor

## Edge-Case & Anti-Over-Edit Guardrails
- Borderline abstracts requiring full-text flag
- Missing abstract fields
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
