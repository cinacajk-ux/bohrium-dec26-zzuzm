# Domain Playbook — z39_ai_faithful_rewrite (ai-e194e609)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Enforce 100% invariance of numbers, units, p-values, sample sizes, citations, and epistemic stance
- Improve flow without adding new causal claims
- Preserve locked spans

## Edge-Case & Anti-Over-Edit Guardrails
- Dense technical clauses with nested conditions
- Mixed EN/ZH terminology
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
