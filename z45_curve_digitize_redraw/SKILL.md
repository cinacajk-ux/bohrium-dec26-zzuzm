---
name: zzu-curve-digitize-redraw
description: "Rule-engine and single-entry pipeline for 曲线图片数据恢复与可编辑矢量重绘 (challenge-c429b75d) using declarative rules.yaml and deterministic verification."
---

# 曲线图片数据恢复与可编辑矢量重绘 (`zzu-curve-digitize-redraw` / `challenge-c429b75d`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **曲线图片数据恢复与可编辑矢量重绘** (`challenge-c429b75d`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Run digitize.py <image> <meta.json> <out_dir> for data.csv (series,x,y) and editable <text> figure.svg
- Inspect debug_overlay.png and override --plot-box/--exclude-box if needed
- Never embed raster in SVG

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/output/result.json
```
**Output Mode (`direct_output`)**: Write structured domain output to `/app/output/result.json` (plus any required CSV/SVG/JSON artifacts), then enrich with full reasoning.

## Stage 3: Edge Cases & Guardrails
- Pure CSS colors (#0000ff), log-Y/fraction-Y axes, inner legends, and gridlines
- Never fabricate numbers, citations, DOIs, or unverified file paths.
- Preserve exact `case_id` and disclose limitations honestly when evidence is incomplete.

## Stage 4: Pre-Delivery Contract Gate
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` and all required auxiliary artifacts exist before finishing.
