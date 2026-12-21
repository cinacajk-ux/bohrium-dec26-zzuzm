# Epistemic Tier Stratification & Ambiguity Retention

- **observed_data_anomaly**: Purely mathematical/statistical deviation observed in the input file.
- **plausible_mechanism_hypothesis**: Bounded explanation grounded in the accompanying paper or physics.
- **unconfirmed_needs_wet_check**: Any root-cause claim requiring new benchtop measurements or re-runs.
- Never collapse `unconfirmed_needs_wet_check` into a fabricated certainty.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
