# SI Dimensional Homogeneity Vector Algebra

- Represent each physical quantity as a 5-tuple `[M, L, T, I, Theta]` (mass, length, time, current, temperature).
- Multiplication adds vectors; division subtracts vectors; exponentiation scales vectors; addition/subtraction requires identical vectors.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
