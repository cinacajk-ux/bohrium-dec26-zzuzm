---
name: zzu-fig-text-bilingual-fix
description: "Fix typos/garbled text and perform exact Chinese, English, or bilingual EN/ZH text replacement in raster figures via image-editing model."
---

# 图表错别字修复与中英双语精准替换 (`zzu-fig-text-bilingual-fix` / `challenge-f2630d48`)

## Role & Scope
This skill guides the Agent through **raster scientific figure editing** for **图表错别字修复与中英双语精准替换** (`challenge-f2630d48`), combining deterministic `/app/work/` spec compilation with the environment's image-generation/editing model and a mandatory visual QA loop.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), `environment/resources.yaml` (image-editing model/tool), and all input `.png`/`.jpg` figures.
3. Read `config/rules.yaml` and `config/prompt_blueprint.md`.

## Stage 2: Deterministic Spec & Prompt Compilation (`/app/work/` ONLY)
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
- **STRICT**: `output_mode` is `work_draft` — NEVER dump a toy SVG or stub into `/app/output/`.

## Verbatim Text Replacement & CJK QA Blueprint
1. **Build Verbatim Diff Table**: Map every `original_span -> exact_target_text` with zero paraphrasing.
2. **Compile Edit Prompt**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to stage the diff table in `/app/work/`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the source image + verbatim replacement table + typography constraints (crisp CJK strokes, level EN/ZH baseline, preserve background texture).
4. **CJK & Typo Visual QA**: Inspect the generated image for garbled strokes, tofu boxes, clipped labels, or untranslated leftovers; regenerate if any defect appears.

## Stage 3: Contract-Exact Delivery & Verification Gate
1. Save the verified final raster image(s) to the exact paths required by `output_contract`, write concise modification notes, and assemble `/app/output/result.json` with exact `case_id`.
2. Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` before finishing.
