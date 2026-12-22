# PRISMA 2020 Arithmetic Conservation & PICO/PECO Rules

## 1. Three Conservation Equations
1. `records_identified - duplicates_removed == records_screened`
2. `records_screened - excluded_title_abstract == full_text_assessed`
3. `full_text_assessed - sum(full_text_exclusion_reasons) == studies_included`

Any discrepancy must be flagged in `uncertainties` and never silently rounded away.
