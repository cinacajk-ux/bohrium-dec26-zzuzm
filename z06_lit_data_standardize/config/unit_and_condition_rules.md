# Unit Conversion & Condition-Context Guard

## 1. Never Merge Distinct Conditions
Literal unit conversion cannot resolve a scientific conflict between different temperatures, pH values, or catalyst loadings. Always include `condition` in the deduplication key.

## 2. Unknown-Unit Quarantine
Any unit outside the verified conversion table goes to `unknown_unit_queue` with `status: "needs_confirmation"`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
