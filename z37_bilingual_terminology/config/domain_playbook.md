# Domain Playbook — z37_bilingual_terminology (challenge-4ca18f1d)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Audit existing library for duplicates and missing evidence (C01)
- Build offline from brief + source-cards without fabricating network search (C02)
- Maintain stable IDs + changes.json (C03)

## Edge-Case & Anti-Over-Edit Guardrails
- Missing full-text deferred to pending-verification.json
- Conflicting translations resolved by authority
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
