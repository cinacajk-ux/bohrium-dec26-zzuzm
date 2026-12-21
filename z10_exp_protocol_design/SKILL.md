---
name: zzu-exp-protocol-design
description: "Rule-engine workflow for experimental protocol design & revision: auditing positive/negative controls, step-dependency DAGs (cycle detection), and prospective cost/time arithmetic across 3 versions."
---

# 实验方案生成与优化 (`zzu-exp-protocol-design` / `challenge-cf1995b5`)

## 0. What this skill is for
An experimental protocol that looks plausible in prose often fails in practice because a negative/blank control is missing, step B depends on step C which depends on step B (a dependency cycle), or the total cost exceeds the contract ceiling.
This skill audits all 3 versioned candidate protocols for required controls, DAG acyclicity, and exact step-by-step cost/duration arithmetic.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| Experimental controls | R1 Positive, negative & blank control check |
| Step dependency DAG | R2 Topological cycle detection |
| Resource arithmetic | R3 Step cost & booking-hour sum vs ceiling |
| Planning honesty | R4 Explicit stop-rules & zero fabricated approvals |

## 1. Files in this package
- `config/rules.yaml` : required control types and DAG validation rules.
- `config/dag_and_controls_spec.md` : control-group checklist and topological sort rules.
- `config/contract_arithmetic_guide.md` : step-level cost and time summation.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Audit 3 Versioned Protocols
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/protocol_audit.json` to check controls, detect DAG cycles, and sum step costs/hours.

## 3. Stage B — Four Core Rules
**R1 Verify required controls.** Flag any protocol missing `positive` or `negative` controls.

**R2 Verify acyclic step DAG.** Run Kahn's topological sort on `steps` (`id`, `deps`); any cycle is a hard defect.

**R3 Exact step arithmetic.** Sum `cost` and `hours` across all steps and compare against contract ceilings.

**R4 Never claim real lab bookings or safety approvals.**

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Materials / Synthesis)
Case: 3 protocol versions (`v1`: valid controls & DAG; `v2`: missing `negative` control; `v3`: cyclic dependency `S1 -> S2 -> S1`). `run` flags `v2` (`missing_controls`) and `v3` (`has_cycle: true`).

## 6. Checklist Before Finishing
1. Controls verified for all 3 versions.
2. Step DAGs verified acyclic.
3. Step cost & duration arithmetic verified.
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
