# Domain Playbook — z18_multidoc_compare (challenge-95061011)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Align identical metrics, conditions, and populations across papers
- Distinguish true empirical conflict from differing experimental conditions
- Cite exact table/page

## Edge-Case & Anti-Over-Edit Guardrails
- Incompatible outcome units across studies
- Missing baseline characteristics
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
