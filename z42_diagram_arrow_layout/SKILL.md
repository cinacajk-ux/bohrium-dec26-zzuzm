---
name: zzu-diagram-arrow-layout
description: "Inspect raster relationship diagrams, build numbered directed-edge checklists, call the image-editing model, and visually verify every arrowhead."
---

# 关系图箭头校正与版面重排 (`zzu-diagram-arrow-layout` / `challenge-1233bebf`)

## Role & Scope
This skill guides the Agent through **raster scientific figure editing** for **关系图箭头校正与版面重排** (`challenge-1233bebf`), combining deterministic `/app/work/` spec compilation with the environment's image-generation/editing model and a mandatory visual QA loop.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), `environment/resources.yaml` (image-editing model/tool), and all input `.png`/`.jpg` figures.
3. Read `config/rules.yaml` and `config/prompt_blueprint.md`.

## Stage 2: Deterministic Spec & Prompt Compilation (`/app/work/` ONLY)
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
- **STRICT**: `output_mode` is `work_draft` — NEVER dump a toy SVG or stub into `/app/output/`.

## Directed-Edge & Layout Reflow Blueprint
1. **Verbatim Node & Edge Inventory**: List every node label verbatim and build a numbered edge table `[E1: Source -> Target (label)]`.
2. **Compile Prompt**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to inspect image dimensions and stage `/app/work/prompt_spec.json`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the source diagram image + target orientation + verbatim node list + `[E1..En]` edge list + negative constraints (`do NOT reverse any arrow`, `do NOT overlap boxes or text`).
4. **Mandatory 3-Iteration Visual QA Loop**: Inspect the generated PNG/JPG! Verify EVERY arrowhead tip and direction against `[E1..En]`. Regenerate (up to 3x) if ANY arrow is reversed, floating, or labels collide.
5. **Deliver**: Save ONLY the verified final raster diagram image + modification log + `/app/output/result.json` (never dump a toy SVG into `/app/output/`).

## Stage 3: Contract-Exact Delivery & Verification Gate
1. Save the verified final raster image(s) to the exact paths required by `output_contract`, write concise modification notes, and assemble `/app/output/result.json` with exact `case_id`.
2. Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` before finishing.
