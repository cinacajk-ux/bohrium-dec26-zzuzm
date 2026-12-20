# Domain Playbook — z36_discussion_hedge_prevent (challenge-b54a152b)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Cover every outline point within exact word/character budget
- Prevent stacked AI hedging while keeping real limitations and negative results
- Bind claims to results

## Edge-Case & Anti-Over-Edit Guardrails
- Tight word budgets requiring concise synthesis
- Negative findings
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
