---
name: zzu-local-edit-version-guard
description: "Rule-engine and single-entry pipeline for 多版本图稿局部修改与防漂移保护 (challenge-0000dcf9) using declarative rules.yaml and deterministic verification."
---

# 多版本图稿局部修改与防漂移保护 (`zzu-local-edit-version-guard` / `challenge-0000dcf9`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **多版本图稿局部修改与防漂移保护** (`challenge-0000dcf9`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Define explicit keep_zones vs edit_zones bounding boxes for v1 -> v2 -> v3
- Diff untouched regions to guarantee zero unintended drift
- Verify target edit

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
**Output Mode (`work_draft`)**: Write diagnostics ONLY to `/app/work/tool_output.json` and author final visual/editorial deliverables directly in `/app/output/`.

## Stage 3: Edge Cases & Guardrails
- Global style shift during local raster edit
- Legend/axis accidental alteration
- Never fabricate numbers, citations, DOIs, or unverified file paths.
- Preserve exact `case_id` and disclose limitations honestly when evidence is incomplete.

## Stage 4: Pre-Delivery Contract Gate
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` and all required auxiliary artifacts exist before finishing.
