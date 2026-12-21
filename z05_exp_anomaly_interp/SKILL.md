---
name: zzu-exp-anomaly-interp
description: "Rule-engine workflow detecting anomalies by Z-score, modified Z-score (MAD) and IQR consensus, reporting with/without-outlier sensitivity and hypothesis-only attribution without deleting data."
---

# Experimental Anomaly Interpretation (`zzu-exp-anomaly-interp` / `challenge-8354c69a`)

## 0. What this skill is for
Anomaly interpretation fails when a single rule removes points or when a cause is stated as fact. A robust analysis uses several detectors, shows how conclusions change with and without the flagged points, and keeps attribution as hypotheses that still need evidence.
This skill reads CSV/JSON traces, runs three detectors, keeps raw observations intact and classifies each consensus anomaly into four attribution buckets.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `AnomalyInterpreter`.
- `config/rules.yaml` : detector thresholds.
- `config/detector_thresholds.md` : formulas and thresholds.
- `config/attribution_buckets.md` : four buckets and the evidence each needs.
- `samples/sample_input.json` : minimal example.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Lists CSV, JSON and text files found.
### Step 2 - Detect
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/anomalies.json
```
Read `anomaly_report` per series and `coverage`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Three detectors, consensus.** Z-score (|z| > 3, or 2.5 when n < 10), modified Z with MAD (> 3.5) and the 1.5 x IQR fence. A point is an anomaly when at least two agree or the robust modified Z fires.

**R2 Never delete.** Raw observations stay in the output; `without_outliers` is a sensitivity summary only.

**R3 Show the sensitivity.** Report n, mean, median and SD with and without the anomalies so the reader sees whether conclusions move.

**R4 Attribution is a hypothesis.** Buckets: `instrument_drift`, `contamination_or_prep`, `entry_or_unit_error`, `genuine_physical_mechanism`. Each carries `evidence_required: true`.

**R5 Unit slips look like factors of ten.** A value about 8x or 1/8 of the median is labelled `entry_or_unit_error` first.

**R6 Cover every series.** Report which files, columns and series were analysed.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `anomaly_report` | object | per series anomalies and summaries |
| `total_anomalies` | integer | count |
| `attribution_buckets` | array | the four labels |
| `coverage` | object | series and files analysed |

## 5. Worked example
Five readings with one 99.0 spike.
```json
{"values": [10.0, 12.0, 11.5, 10.8, 99.0]}
```
Expected engine output (abridged):
```json
{"total_anomalies": 1, "anomaly_report": {"values": {"anomalies": [{"index": 4, "attribution_hypothesis": "entry_or_unit_error"}]}}}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Fewer than four points | No detector can run; say so |
| All values identical | SD and MAD are zero; report no anomalies |
| Contiguous run of 3+ high points | Label as possible genuine mechanism |
| Excel or MATLAB file only | Report it under coverage as not parsed |
| Mixed units in one column | Flag as possible unit error before any statistics |
| User asks to drop outliers | Provide the sensitivity table, keep raw data |

## 7. Checklist before finishing
1. All series listed in coverage
2. Three detectors reported
3. With/without summaries present
4. Attribution marked as hypothesis
5. Raw data preserved
6. `verify` printed `passed: true`

## 8. Reference tables

### Detector Thresholds (z05)

| Detector | Formula | Flag when |
| :--- | :--- | :--- |
| Z-score | (x - mean) / sd | abs > 3.0 (2.5 if n < 10) |
| Modified Z | 0.6745 (x - median) / MAD | abs > 3.5 |
| IQR fence | Q1 - 1.5 IQR, Q3 + 1.5 IQR | outside |

Consensus: two or more detectors, or modified Z alone because it is robust to the outlier itself. Z-score is weakest on small samples because the outlier inflates the SD.

## Small samples
With fewer than four points no detector is run. With four to nine points the Z threshold is lowered to 2.5 because one extreme value inflates the standard deviation and hides itself; the modified Z with MAD is the primary signal there.
If every value is identical the MAD and SD are zero and nothing can be flagged; say that explicitly rather than reporting an empty list without comment.

### Attribution Buckets (z05)

| Bucket | Typical signature | Evidence needed |
| :--- | :--- | :--- |
| instrument_drift | anomalies at the start or end of a long run | calibration log, blank drift |
| contamination_or_prep | isolated spike | prep notes, replicate |
| entry_or_unit_error | about 8x or 1/8 of the median | raw instrument file |
| genuine_physical_mechanism | run of three or more points | independent measurement |

Wording: use "consistent with" and name the evidence that would confirm it.

## Reporting pattern
For each series give: n, number of anomalies, the detectors that fired, the with/without summaries and one sentence on whether the conclusion changes. If the conclusion is unchanged say so; that is a useful result.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
