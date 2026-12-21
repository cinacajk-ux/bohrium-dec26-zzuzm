# Effect Sizes and Multiplicity (z31)

Every p-value needs a magnitude: Cohen's d / Hedges' g for means, odds or hazard ratio with 95% CI for binary or time-to-event, eta squared for ANOVA.
With three or more tests state the family and the correction: Bonferroni (conservative), Holm (uniformly better), Benjamini-Hochberg (FDR, exploratory work). Report adjusted p-values next to the raw ones.
Leakage: any step that learns from data (scaling, imputation, feature selection, hyper-parameter search) must be fitted on training folds only.

## Reporting template
For each finding write: the code, one quoted sentence as evidence, why it matters (bias, power, inflated type-I error) and a single concrete fix. Prefer 'report the 95% CI of the mean difference next to p' over 'improve statistics'.
Recommendation rule: two or more major items -> `major_revision`; only minor items -> `minor_revision`; none -> `accept_as_is`.
Always verify whether confidence intervals and exact p-values (rather than thresholds like p < 0.05 alone) are provided in the Results text and tables.
When multiple primary endpoints are tested in parallel, explicitly state the family-wise error rate or false-discovery-rate control procedure used across all endpoints.
