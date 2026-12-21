# Domain Playbook — z08_paper_repro_verify (challenge-da62e8d4)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Verify reported metrics against recomputed script outputs within tolerance
- Audit random seed, split, and preprocessing consistency
- Classify discrepancies honestly

## Edge-Case & Anti-Over-Edit Guardrails
- Missing hyperparameter values in paper text
- Stochastic variance across seeds
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
