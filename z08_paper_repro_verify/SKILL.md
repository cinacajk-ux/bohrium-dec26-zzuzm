---
name: zzu-paper-repro-verify
description: "Rule-engine workflow for paper reproducibility verification: executing bundled candidate numerical scripts, comparing metrics against paper baselines within abs_tol/rel_tol, and attributing discrepancies."
---

# 论文复现与方法验证 (`zzu-paper-repro-verify` / `challenge-da62e8d4`)

## 0. What this skill is for
Reproducibility verification fails when an Agent guesses what a script *would* output instead of actually running it, or ignores pre-declared tolerances (`abs_tol` / `rel_tol`) and missing original data/repo items.
This skill captures the real Python/OS environment, executes the bundled candidate numerical methods, compares observed metrics against paper baselines, and classifies discrepancies (`env`, `data`, `implementation`, `paper_underspec`).

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| 找得齐 (Asset & gap inventory) | R1 Environment & missing-data registry |
| 跑得对 (Real execution) | R2 Execute candidate scripts (`exec-candidates`) |
| 对得上 (Tolerance check) | R3 `abs_tol` / `rel_tol` metric comparison |
| 讲得清 (Attribution) | R4 Calibrated verdict (`reproducible` / `partially_reproducible` / `not_reproducible`) |

## 1. Files in this package
- `config/rules.yaml` : tolerance defaults and discrepancy categories.
- `config/repro_execution_spec.md` : executing candidate scripts and recording environment snapshots.
- `config/discrepancy_attribution.md` : classifying `env`, `data`, `implementation`, and `paper_underspec`.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Execute Candidates & Compare
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/repro_report.json` to execute candidate `.py` scripts in `--input-dir` and compare their outputs against `baseline_metric` within `abs_tol`.

## 3. Stage B — Four Core Rules
**R1 Execute actual candidate scripts.** Never fabricate metrics without running the code.

**R2 Record real environment.** Log Python version, platform, and missing original data/repo items.

**R3 Apply pre-declared tolerances.** Compare `|observed - baseline| <= abs_tol`.

**R4 Calibrated verdict.** Assign `reproducible`, `partially_reproducible`, or `not_reproducible` with explicit discrepancy attribution.

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Numerical Methods)
Case: `method_a.py` prints `{"metric": 0.951}` (baseline `0.95`, `abs_tol=0.01` -> PASS); `method_b.py` prints `{"metric": 0.80}` (diff `0.15 > 0.01` -> FAIL, `implementation` discrepancy).

## 6. Checklist Before Finishing
1. Both candidate scripts executed cleanly.
2. Metrics compared against baseline with `abs_tol`.
3. Missing original data/repo items preserved in `uncertainties`.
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
## 十二、交付核对清单 / Delivery Verification Summary
- 确认 `/app/work/` 中的诊断日志与 `/app/output/result.json` 中的主结果、证据定位完全一致。
- 确认所有未报告项、未知单位、缺失对照或未证实原因均已如实写入 `uncertainties`，绝不编造。
- 确认最终交付文件通过契约校验（`passed: true`）且未改动 `/input` 原始输入。
