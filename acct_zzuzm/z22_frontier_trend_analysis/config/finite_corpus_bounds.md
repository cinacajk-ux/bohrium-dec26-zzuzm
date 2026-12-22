# Finite-Corpus & Temporal-Cutoff Guards

## 1. Small-Sample Guard
When `C_start < 3`, percentage growth is unstable (1 -> 3 is +200%). Always report raw counts alongside CAGR and attach `low_base_warning`.

## 2. Partial-Year & Venue Bias
- Never compare a partial current year (e.g., Q1-Q2) directly against full prior years without normalizing or excluding it from CAGR.
- State the exact corpus scope (venues, years, total records) in `uncertainties` so trends are not over-generalized beyond `/input`.
