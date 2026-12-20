---
name: zzu-local-edit-version-guard
description: "Perform strictly localized raster figure edits across sequential versions (v1 -> v2 -> v3) using explicit keep_zones vs edit_zones protection."
---

# 多版本图稿局部修改与防漂移保护 (`zzu-local-edit-version-guard` / `challenge-0000dcf9`)

## Role & Scope
This skill guides the Agent through **raster scientific figure editing** for **多版本图稿局部修改与防漂移保护** (`challenge-0000dcf9`), combining deterministic `/app/work/` spec compilation with the environment's image-generation/editing model and a mandatory visual QA loop.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), `environment/resources.yaml` (image-editing model/tool), and all input `.png`/`.jpg` figures.
3. Read `config/rules.yaml` and `config/prompt_blueprint.md`.

## Stage 2: Deterministic Spec & Prompt Compilation (`/app/work/` ONLY)
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
- **STRICT**: `output_mode` is `work_draft` — NEVER dump a toy SVG or stub into `/app/output/`.

## Localized Edit & Anti-Drift Blueprint
1. **Zone Partitioning**: Define explicit `keep_zones` (untouched panels, axes, legends, background) vs `edit_zones` bounding boxes for `v1 -> v2 -> v3`.
2. **Compile Local-Edit Spec**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to record image dimensions and `edit_zones`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the prior version image + strict local-edit prompt instructing ZERO changes outside `edit_zones`.
4. **Non-Drift Visual Diff QA**: Compare untouched regions against the prior version. If global style, fonts, or untouched panels drifted, regenerate with tighter keep-zone constraints.

## Stage 3: Contract-Exact Delivery & Verification Gate
1. Save the verified final raster image(s) to the exact paths required by `output_contract`, write concise modification notes, and assemble `/app/output/result.json` with exact `case_id`.
2. Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` before finishing.
