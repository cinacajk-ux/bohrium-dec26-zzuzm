---
name: zzu-exp-anomaly-interp
description: "Rule-engine workflow for experimental anomaly detection and epistemic interpretation over CSV/JSON/multi-sheet XLSX: IQR/MAD/CV diagnostics, 3-tier certainty stratification, and zero wet-lab fabrication."
---

# 实验异常现象解释 (`zzu-exp-anomaly-interp` / `challenge-8354c69a`)

## 0. What this skill is for
Experimental datasets—such as 197 bending traces, 5-split computational benchmarks, or 12-sheet analytical workbooks—often contain sudden spikes, drift, or high replicate CV%. Jumping straight to a fabricated wet-lab root cause ("the operator dropped the sample") is scientifically invalid.
This skill parses `.csv`, `.tsv`, `.json`, and multi-sheet `.xlsx` workbooks natively, flags quantitative anomalies (IQR fences, Modified Z-score / MAD, replicate CV%, step jumps), and stratifies every explanation into three strict epistemic tiers.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| Anomaly detection accuracy | R1 IQR + MAD + step-jump diagnostics |
| Epistemic honesty | R2 3-tier certainty stratification |
| Zero fabrication | R3 Never invent wet-lab measurements or replicates |
| Ambiguity retention | R4 Preserve source unit/method/threshold ambiguities |

## 1. Files in this package
- `config/rules.yaml` : MAD/IQR thresholds, CV% limits, and 3-tier epistemic labels.
- `config/xlsx_and_trace_spec.md` : native multi-sheet `.xlsx` XML parsing and trace diagnostics.
- `config/epistemic_tiers_guide.md` : separating `observed_data_anomaly` from `plausible_mechanism_hypothesis` and `unconfirmed_needs_wet_check`.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Discover & Parse Multi-Sheet Workbooks
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/anomaly_report.json` to parse `.xlsx` (`xl/workbook.xml`, `xl/sharedStrings.xml`, `xl/worksheets/sheet*.xml`), `.csv`, and `.json`, and compute IQR fences and Modified Z-scores (`|0.6745 * (x - med) / MAD| > 3.5`).

## 3. Stage B — Four Core Rules
**R1 Quantitative anomaly first.** Locate exact sheet/row/column indices and numeric deviations before proposing any physical explanation.

**R2 Three-tier epistemic stratification.** Tag every finding:
- `observed_data_anomaly` (directly computed from traces/cells)
- `plausible_mechanism_hypothesis` (bounded physical/computational hypothesis consistent with source paper)
- `unconfirmed_needs_wet_check` (cannot be resolved without new wet-lab/bench experiments)

**R3 Zero wet-lab fabrication.** Never invent unmeasured replicates, instrument logs, or definitive root causes not present in `/input`.

**R4 Retain source ambiguities.** If source units, methods, or thresholds are ambiguous, record them explicitly under `uncertainties`.

## 4. Stage C — Deliver & Verify
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`. Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Materials / Bending Traces)
Case: 3-point bending workbook (`traces.xlsx`, 2 sheets) with peak load `~120 N` and one row at `480 N` (`Modified Z > 10`).
- `run` parses both sheets, flags `480 N` as `observed_data_anomaly` (Sheet1, row 4), proposes `plausible_mechanism_hypothesis` (fixture slip or grip artifact), and marks definitive cause as `unconfirmed_needs_wet_check`.

## 6. Checklist Before Finishing
1. All `.xlsx` sheets and `.csv` traces parsed.
2. Every anomaly tagged with exact sheet/row locator and epistemic tier.
3. Zero fabricated wet-lab measurements or causes.
4. `verify` printed `passed: true`.


## Output Contract & Traceability
Every run must emit `/app/output/result.json` containing `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- `evidence`: list exact file paths, row indices, or equation IDs supporting each result.
- `uncertainties`: list missing inputs, unconfirmed hypotheses, or out-of-scope items honestly.

## Edge-Case & Escalation Matrix
| Edge Case | Detection Signal | Required Action |
| :--- | :--- | :--- |
| Missing input file | `scan.json` count == 0 | Record under `uncertainties`; do not fabricate |
| Conflicting metadata | File content != label | Trust actual file content |
| Out-of-domain value | Domain validator fails | Flag explicitly; never silently clamp |


## Pre-Delivery Domain Verification Notes
- Confirm every computed statistic, domain check, or classification traces directly to `/input` files.
- Confirm zero fabricated measurements, zero unconfirmed root causes, and zero out-of-domain parameters.
- Confirm `/app/output/result.json` includes `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Confirm all intermediate artifacts remain under `/app/work/` and never overwrite raw inputs.


## Reproducibility & Audit Trail
- Record the exact input file names, row/sheet counts, and any skipped or quarantined records under `/app/work/`.
- Preserve all units, precision, and confidence/uncertainty bounds verbatim from the source materials.
- Verify that every claim in `result` has a matching entry in `evidence`, and every missing or ambiguous item is listed in `uncertainties`.
- Confirm the final `/app/output/result.json` passes the contract check before finishing.
## Concrete Diagnostic Walkthrough & Expected Output
When invoked on a real case in `/input`, `tools/pipeline.py run` writes structured diagnostics under `/app/work/` before you draft `/app/output/result.json`:
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Always inspect `/app/work/diag.json` first: every flagged anomaly, quarantined unit, dimensional mismatch, tolerance exceedance, or out-of-domain parameter must be carried into `/app/output/result.json` under `evidence` and `uncertainties` without silent coercion.
