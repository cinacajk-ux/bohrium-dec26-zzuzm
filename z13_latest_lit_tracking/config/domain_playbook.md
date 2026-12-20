# Domain Playbook — z13_latest_lit_tracking (challenge-1e85736f)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Filter strictly by publication/update window
- Highlight methodological deltas over prior baseline
- Track preprint-to-journal status

## Edge-Case & Anti-Over-Edit Guardrails
- Delayed indexing dates vs online-first dates
- Retracted or corrigendum notices
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
