# Controls & Step-Dependency DAG Specification

- Every protocol must declare `positive` and `negative` controls.
- Steps with `deps` form a directed graph; use Kahn's algorithm to detect cycles.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
