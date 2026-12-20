# Domain Playbook — z38_ai_context_judge (ai-53cb5f80)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Output ONLY binary '应修改' or '应保留' per candidate anchor
- Protect enumerated methods, definitions, and evidence-bounded comparisons
- Never rewrite source text

## Edge-Case & Anti-Over-Edit Guardrails
- Form-triggered AI markers that serve valid academic functions
- Scope expansion attempts
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
