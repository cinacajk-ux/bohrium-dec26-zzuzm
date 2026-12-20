# Domain Playbook — z19_systematic_review (challenge-51977f9b)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Enforce PRISMA count arithmetic: identified - duplicates == screened == excluded + full_text
- Apply PICO screening criteria
- Never silently drop records

## Edge-Case & Anti-Over-Edit Guardrails
- Unresolved screening ties flagged for dual review
- Missing full-text PDFs
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
