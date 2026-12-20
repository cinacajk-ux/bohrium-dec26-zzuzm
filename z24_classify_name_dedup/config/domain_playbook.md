# Domain Playbook — z24_classify_name_dedup (challenge-666fefb0)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Apply canonical naming conventions consistently
- Track duplicate cluster lineage and merge rationale
- Never silently merge distinct entities

## Edge-Case & Anti-Over-Edit Guardrails
- Homonyms across subfields
- Abbreviation collisions
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
