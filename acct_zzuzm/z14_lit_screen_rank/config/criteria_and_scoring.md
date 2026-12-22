# Criteria and Scoring (z14)

Criteria keys: `include` (all must appear), `exclude` (any triggers), `allowed_designs`, `year_min`, `pico` {population, intervention, comparison, outcome}.
Score = 0.40 relevance + 0.30 rigor + 0.15 sample + 0.15 recency.
Rigor: RCT 1.0, cohort 0.7, case-control 0.6, cross-sectional 0.45, review 0.3, case report 0.2, unknown 0.4.
Sample = min(1, log10(n+1)/3.5); recency = clamp((year-2010)/16).

## Matching notes
Terms are matched case-insensitively as plain substrings in title, abstract and design. Provide synonyms as separate `include` entries only if any one of them is acceptable; otherwise every listed term must appear. Report which terms were missing for each excluded paper so reviewers can adjust the criteria rather than re-read the paper.
Record the exact screening timestamp and corpus size so any downstream PRISMA flow diagram remains reproducible.
