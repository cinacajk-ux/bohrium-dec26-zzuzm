---
name: zzu-series-style-unify
description: "Unify font family, palette, stroke width, legend placement, and axis styling across all figures while preserving 100% of underlying data."
---

# 系列科研图表风格统一 (`zzu-series-style-unify` / `challenge-c6011c12`)

## Role & Scope
This skill guides the Agent through **raster scientific figure editing** for **系列科研图表风格统一** (`challenge-c6011c12`), combining deterministic `/app/work/` spec compilation with the environment's image-generation/editing model and a mandatory visual QA loop.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), `environment/resources.yaml` (image-editing model/tool), and all input `.png`/`.jpg` figures.
3. Read `config/rules.yaml` and `config/prompt_blueprint.md`.

## Stage 2: Deterministic Spec & Prompt Compilation (`/app/work/` ONLY)
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
- **STRICT**: `output_mode` is `work_draft` — NEVER dump a toy SVG or stub into `/app/output/`.

## Style Unification Blueprint
1. **Inventory All Figures**: Inspect every input figure (`.png`/`.jpg`/`.svg`) and record dimensions, font sizes, colors, and axis ranges.
2. **Define Canonical Style Spec**:
   - Font: `DejaVu Sans` / `Noto Sans CJK SC`, title 12pt bold, axis labels 10.5pt, ticks 9pt.
   - Palette: Okabe-Ito colorblind-safe (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`).
   - Line width: `2.0pt` data lines, `1.0pt` spines, `0.6pt` light-gray gridlines.
3. **Call Image-Editing / Vector Redraw Model**: Check `environment/resources.yaml` for the environment's image-generation/editing model; pass each figure + canonical style spec.
4. **Side-by-Side Visual QA**: Verify all output figures share identical typography, palette, and legend alignment with zero data distortion.

## Stage 3: Contract-Exact Delivery & Verification Gate
1. Save the verified final raster image(s) to the exact paths required by `output_contract`, write concise modification notes, and assemble `/app/output/result.json` with exact `case_id`.
2. Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` before finishing.
