---
name: zzu-formula-math-reasoning
description: "Rule-engine workflow for scientific formula parsing and mathematical reasoning: symbol-to-paper alignment, SI dimensional homogeneity vector algebra, and AST-safe numerical sanity checks."
---

# 公式解析与数学推理 (`zzu-formula-math-reasoning` / `challenge-7c37626c`)

## 0. What this skill is for
Reading a paper's equations fails when symbols are left undefined, dimensional units on LHS and RHS do not match, or a sign/factor error slips into a derivation.
This skill aligns every symbol to its paper definition, checks SI dimensional homogeneity `[M, L, T, I, Theta]` via vector algebra, and runs AST-safe numerical substitution and limiting-case checks.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| Symbol alignment | R1 Symbol-to-definition ledger |
| Dimensional consistency | R2 SI 5-vector homogeneity check (`check-dim`) |
| Symbolic & numeric check | R3 AST-safe substitution & limiting cases |
| Honesty on gaps | R4 Flag undefined symbols without inventing proofs |

## 1. Files in this package
- `config/rules.yaml` : SI base dimension vectors and tolerance rules.
- `config/si_dimension_algebra.md` : `[M, L, T, I, Theta]` exponent rules.
- `config/symbol_and_limit_checks.md` : AST-safe evaluation and limiting-case checks.
- `tools/pipeline.py` : `scan`, `run`, `check-dim`, `verify`.

## 2. Stage A — Parse & Check Dimensions
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/formula_audit.json` to check SI dimensional homogeneity and evaluate numerical test points safely.

## 3. Stage B — Four Core Rules
**R1 Align every symbol.** Map each symbol to its physical quantity, SI unit, and paper equation/paragraph locator. Flag any undefined symbol.

**R2 Verify SI dimensional homogeneity.** Compute `[M, L, T, I, Theta]` exponent vectors for LHS and RHS. Any mismatch is a hard error.

**R3 Numerical & limiting-case sanity.** Evaluate test substitutions via `ast.parse` safe arithmetic (never raw `eval`) and check boundary limits.

**R4 Never invent missing proofs.** If a derivation step or constant is missing from the paper, report it under `uncertainties`.

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Physics / Mechanics)
Case: `F = m * a` (LHS `[1, 1, -2, 0, 0]`, RHS `[1, 0, 0, 0, 0] + [0, 1, -2, 0, 0] = [1, 1, -2, 0, 0]` -> PASS) vs `E = m * v` (LHS `[1, 2, -2, 0, 0]`, RHS `[1, 1, -1, 0, 0]` -> MISMATCH flagged).

## 6. Checklist Before Finishing
1. All symbols aligned to paper definitions.
2. SI dimensional homogeneity checked for every equation.
3. Undefined symbols flagged without fabrication.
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
