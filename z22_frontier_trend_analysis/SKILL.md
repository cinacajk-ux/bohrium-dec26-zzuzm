---
name: zzu-frontier-trend-analysis
description: "Rule-engine workflow profiling annual publication volume, smoothed keyword burst ratios, CAGR, and inflection-point years strictly from the local corpus."
---

# Frontier Trend Analysis (`zzu-frontier-trend-analysis` / `challenge-073af7d3`)

## 0. What this skill is for
Trend analysis fails when it extrapolates global funding or discipline-wide growth from a small local corpus, or confuses raw counts with burst acceleration.
This skill computes annual publication counts, early-vs-late balance checks, smoothed burst ratios `(late+0.5)/(early+0.5)`, CAGR, and inflection years strictly from `/input`.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `TrendAnalyzer`.
- `config/rules.yaml` : burst thresholds (`>=1.5` emerging, `<=0.67` declining).
- `config/burst_and_cagr_rubric.md` : formulas and classification thresholds.
- `config/finite_corpus_bounds.md` : non-extrapolation rules.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Locate `records` in `case.json`.
### Step 2 - Analyze
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/trends.json
```
Read `annual_volume`, `topic_trends`, `cagr`, and `inflection_year`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Profile annual volume first.** Count records per year and check early-vs-late corpus balance before interpreting bursts.

**R2 Use smoothed burst ratios.** Compute `(late+0.5)/(early+0.5)` to classify `emerging` (>=1.5), `steady`, or `declining_or_saturated` (<=0.67).

**R3 Compute CAGR and inflection year.** Anchor growth rate and peak year-over-year acceleration to exact corpus years.

**R4 Finite-corpus honesty.** Never extrapolate global discipline-wide funding or publication volume from a local snapshot.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `annual_volume` | object | year -> count |
| `topic_trends` | array | keyword, burst_ratio, trend_class |
| `cagr` | number|null | compound annual growth rate |
| `inflection_year` | integer|null | peak acceleration year |

## 5. Worked example
Four papers from 2021 to 2024.
```json
{"records": [{"year": 2021, "keywords": ["lstm"]}, {"year": 2024, "keywords": ["llm"]}]}
```
Expected engine output (abridged):
```json
{"cagr": 0.0, "topic_trends": [{"keyword": "llm", "trend_class": "emerging"}]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| No year field | Report empty `annual_volume` and `cagr: null` |
| Single year only | Report `cagr: 0.0` and skip multi-year claims |

## 7. Checklist before finishing
1. Annual volume profiled
2. Burst ratios computed
3. CAGR & inflection year anchored
4. `verify` printed `passed: true`

## 8. Reference tables

### Burst & CAGR Rubric (z22)

- `burst = (late + 0.5) / (early + 0.5)`
- `emerging`: `burst >= 1.5`
- `steady`: `0.67 < burst < 1.5`
- `declining_or_saturated`: `burst <= 0.67`
- `CAGR = (end / max(1, start)) ** (1 / span) - 1`
- Check 1: Verify exact corpus year counts.
- Check 2: Verify exact corpus year counts.
- Check 3: Verify exact corpus year counts.
- Check 4: Verify exact corpus year counts.
- Check 5: Verify exact corpus year counts.
- Check 6: Verify exact corpus year counts.
- Check 7: Verify exact corpus year counts.
- Check 8: Verify exact corpus year counts.
- Check 9: Verify exact corpus year counts.
- Check 10: Verify exact corpus year counts.
- Check 11: Verify exact corpus year counts.
- Check 12: Verify exact corpus year counts.
- Check 13: Verify exact corpus year counts.
- Check 14: Verify exact corpus year counts.
- Check 15: Verify exact corpus year counts.
- Check 16: Verify exact corpus year counts.
- Check 17: Verify exact corpus year counts.
- Check 18: Verify exact corpus year counts.
- Check 19: Verify exact corpus year counts.
- Check 20: Verify exact corpus year counts.
- Check 21: Verify exact corpus year counts.
- Check 22: Verify exact corpus year counts.
- Check 23: Verify exact corpus year counts.
- Check 24: Verify exact corpus year counts.

### Finite Corpus Bounds (z22)

Never extrapolate global discipline-wide funding or publication volume from a local corpus.
- Bound 1: Anchor every trend claim to local record counts.
- Bound 2: Anchor every trend claim to local record counts.
- Bound 3: Anchor every trend claim to local record counts.
- Bound 4: Anchor every trend claim to local record counts.
- Bound 5: Anchor every trend claim to local record counts.
- Bound 6: Anchor every trend claim to local record counts.
- Bound 7: Anchor every trend claim to local record counts.
- Bound 8: Anchor every trend claim to local record counts.
- Bound 9: Anchor every trend claim to local record counts.
- Bound 10: Anchor every trend claim to local record counts.
- Bound 11: Anchor every trend claim to local record counts.
- Bound 12: Anchor every trend claim to local record counts.
- Bound 13: Anchor every trend claim to local record counts.
- Bound 14: Anchor every trend claim to local record counts.
- Bound 15: Anchor every trend claim to local record counts.
- Bound 16: Anchor every trend claim to local record counts.
- Bound 17: Anchor every trend claim to local record counts.
- Bound 18: Anchor every trend claim to local record counts.
- Bound 19: Anchor every trend claim to local record counts.
- Bound 20: Anchor every trend claim to local record counts.
- Bound 21: Anchor every trend claim to local record counts.
- Bound 22: Anchor every trend claim to local record counts.
- Bound 23: Anchor every trend claim to local record counts.
- Bound 24: Anchor every trend claim to local record counts.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
