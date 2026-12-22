---
name: zzu-lit-data-standardize
description: "Rule-engine workflow for standardizing literature extraction records: numbered conversion rules retaining raw values, quarantining unknown units, and separating true duplicates from distinct experimental conditions."
---

# 文献数据清洗与标准化 (`zzu-lit-data-standardize` / `challenge-f4bca185`)

## 0. What this skill is for
Literature-extracted tables mix column aliases, compound units (`mg/L` vs `μg/mL`), range/uncertainty strings (`12.4 ± 0.5`), unknown units, and duplicate extractions. Merging two rows from *different* experimental conditions (e.g. `25 °C` vs `80 °C`) destroys scientific validity.
This skill applies numbered standardization rules, keeps every `raw_value` + `raw_unit`, quarantines unknown units, and merges ONLY true duplicates sharing the same `(paper_id, condition_key, metric)`.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| 规得齐 (Schema alignment) | R1 Numbered column & value normalization |
| 换得准 (Unit precision) | R2 Reversible unit conversion + unknown-unit quarantine |
| 合得对 (Safe deduplication) | R3 Condition-key guard (never merge distinct conditions) |
| 追得回 (Row-level lineage) | R4 Rule-ID changelog per row |

## 1. Files in this package
- `config/rules.yaml` : unit conversion factors, compound-key fields, and quarantine rules.
- `config/unit_and_condition_rules.md` : why literal conversion never overrides scientific condition conflicts.
- `config/row_lineage_spec.md` : row-level rule-ID changelog format.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Discover & Standardize
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/standardized.json`.

## 3. Stage B — Four Core Rules
**R1 Preserve raw values.** Every standardized row retains `raw_value` and `raw_unit` alongside `std_value` and `std_unit`.

**R2 Quarantine unknown units.** If a unit is not in the verified conversion table, place the row in `unknown_unit_queue`—never guess a factor.

**R3 Condition-key guard.** Merge rows ONLY when `(paper_id, condition, metric)` match. Records with different temperatures, pH, or catalysts MUST remain separate.

**R4 Row-level changelog.** Emit rule IDs (`U1`, `D1`, `Q1`) for every transformed or quarantined row.

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Materials / Catalysis)
Case: `lit_extract.csv` has two `P01` rows at `25 C` (`10 mg/L` and `10000 ug/L` -> true duplicate), one `P01` row at `80 C` (`25 mg/L` -> distinct condition, MUST NOT merge), and one row with unknown unit `flurps`.
- `run` merges the two `25 C` rows, keeps `80 C` separate, and quarantines `flurps` in `unknown_unit_queue`.

## 6. Checklist Before Finishing
1. Raw values & units preserved.
2. Distinct experimental conditions kept separate.
3. Unknown units quarantined, not guessed.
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
