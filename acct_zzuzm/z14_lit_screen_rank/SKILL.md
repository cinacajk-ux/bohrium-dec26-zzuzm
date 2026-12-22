---
name: zzu-lit-screen-rank
description: "Rule-engine workflow applying explicit PICO inclusion/exclusion criteria, a transparent weighted score, a borderline review pool and a PRISMA exclusion tally."
---

# Literature Screening and Ranking (`zzu-lit-screen-rank` / `challenge-2dd1f64c`)

## 0. What this skill is for
Screening is only useful when each decision can be audited. Opaque ranking, missing exclusion reasons and no list of borderline papers all make a shortlist untrustworthy.
This skill evaluates every candidate against explicit criteria, records every exclusion reason, scores included papers with published weights and tallies the reasons PRISMA-style.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `ScreeningRanker`.
- `config/rules.yaml` : weights.
- `config/criteria_and_scoring.md` : criteria keys and score formula.
- `config/prisma_tally_guide.md` : how to report exclusions.
- `samples/sample_input.json` : minimal example.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Find candidates and criteria in `case.json`.
### Step 2 - Screen
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/screen.json
```
Read the shortlist, `excluded`, `borderline_review_pool` and `prisma_exclusion_tally`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Criteria are explicit.** `include` terms, `exclude` terms, `allowed_designs`, `year_min` and `pico` elements come from the case; none are invented.

**R2 Every exclusion has a reason.** A candidate may carry several reasons; all are recorded.

**R3 Score with published weights.** relevance 0.40 (PICO coverage), rigor 0.30 (design), sample 0.15 (log10 n), recency 0.15.

**R4 Borderline pool.** Excluded for exactly one reason with PICO coverage >= 0.5: send to human review instead of silently dropping.

**R5 PRISMA tally.** Count exclusions per reason class so the flow diagram can be filled.

**R6 No hidden judgement.** If a field is missing the engine lowers the score or marks the reason; it never fills in a value.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `ranked_shortlist` | array | id, score, pico coverage |
| `excluded` | array | id and reasons |
| `borderline_review_pool` | array | single-reason exclusions |
| `prisma_exclusion_tally` | object | reason -> count |
| `counts` | object | screened, included, excluded |

## 5. Worked example
Two candidates; one is a 2008 paper.
```json
{"criteria": {"year_min": 2015, "include": ["stroke"]}, "candidates": [{"id": "A", "title": "Stroke RCT", "year": 2020, "design": "rct", "n": 400}, {"id": "B", "title": "Stroke study", "year": 2008}]}
```
Expected engine output (abridged):
```json
{"counts": {"screened": 2, "included": 1, "excluded": 1}, "prisma_exclusion_tally": {"year<2015": 1}}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| No criteria supplied | Include nothing by rule; report a note and rank by score only |
| Design missing | Rigor weight uses the neutral 0.4 |
| Duplicate ids | Report and keep the first |
| Abstract absent | Match on title only and lower confidence |
| All candidates excluded | Return empty shortlist with the tally |
| Chinese titles | Terms are matched as plain substrings |

## 7. Checklist before finishing
1. Criteria echoed back
2. Every exclusion has a reason
3. Weights stated
4. Borderline pool present
5. PRISMA tally present
6. `verify` printed `passed: true`

## 8. Reference tables

### Criteria and Scoring (z14)

Criteria keys: `include` (all must appear), `exclude` (any triggers), `allowed_designs`, `year_min`, `pico` {population, intervention, comparison, outcome}.
Score = 0.40 relevance + 0.30 rigor + 0.15 sample + 0.15 recency.
Rigor: RCT 1.0, cohort 0.7, case-control 0.6, cross-sectional 0.45, review 0.3, case report 0.2, unknown 0.4.
Sample = min(1, log10(n+1)/3.5); recency = clamp((year-2010)/16).

## Matching notes
Terms are matched case-insensitively as plain substrings in title, abstract and design. Provide synonyms as separate `include` entries only if any one of them is acceptable; otherwise every listed term must appear. Report which terms were missing for each excluded paper so reviewers can adjust the criteria rather than re-read the paper.
Record the exact screening timestamp and corpus size so any downstream PRISMA flow diagram remains reproducible.

### PRISMA Tally Guide (z14)

Reasons are grouped by their prefix: `year`, `excluded_term`, `design_not_allowed`, `missing_include_term`.
Report identified, screened, excluded (per reason) and included so the counts reconcile: screened = included + excluded.
Borderline papers are excluded on exactly one reason but looked relevant; list them for a second reviewer.

## Audit trail
Keep the raw criteria object in the output so another reviewer can reproduce the screen. When two papers tie on score the one with the larger n ranks first; if still tied, the more recent year.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
