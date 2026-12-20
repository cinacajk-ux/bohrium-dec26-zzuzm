---
name: zzu-lit-data-standardize
description: "Rule-engine and single-entry pipeline for 文献实验数据提取与SI单位标准化 (challenge-f4bca185) using declarative rules.yaml and deterministic verification."
---

# 文献实验数据提取与SI单位标准化 (`zzu-lit-data-standardize` / `challenge-f4bca185`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **文献实验数据提取与SI单位标准化** (`challenge-f4bca185`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Convert all reported measurements to canonical SI units
- Bind every extracted value to exact source_id and table/page locator
- Flag ambiguous units

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/output/result.json
```
**Output Mode (`direct_output`)**: Write structured domain output to `/app/output/result.json` (plus any required CSV/SVG/JSON artifacts), then enrich with full reasoning.

## Stage 3: Edge Cases & Guardrails
- Mixed unit prefixes (mM vs uM, kcal/mol vs kJ/mol)
- Missing error-bar definitions (SD vs SEM)
- Never fabricate numbers, citations, DOIs, or unverified file paths.
- Preserve exact `case_id` and disclose limitations honestly when evidence is incomplete.

## Stage 4: Pre-Delivery Contract Gate
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` and all required auxiliary artifacts exist before finishing.
