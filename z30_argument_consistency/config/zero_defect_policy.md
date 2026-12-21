# Zero-Defect Policy (z30)

A clean draft must produce `finding_count: 0`. Before reporting a finding ask:
1. Is the discrepancy explained in the text (dropout, subgroup, different time point)?
2. Do both numbers refer to the same population and metric?
3. Is the causal word part of a stated hypothesis or of a cited prior claim?
If any answer is yes, do not report. False positives cost as much as misses.

## Worked contrast
- Inconsistent: Abstract `n = 120`, Methods `n = 98`, no dropout sentence -> `n_mismatch` (major).
- Consistent: Abstract `n = 120`, Methods `n = 120 enrolled, 98 analysed after exclusions` -> no finding.
- Hypothesis wording: 'we hypothesise that X causes Y' in an observational study is not a `logic_jump`; 'X causes Y' as a result statement is.
Keep the evidence short: section names plus the two conflicting values are enough for the reviewer.
