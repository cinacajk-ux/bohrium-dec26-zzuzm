## Verbatim Text Replacement & CJK QA Blueprint
1. **Build Verbatim Diff Table**: Map every `original_span -> exact_target_text` with zero paraphrasing.
2. **Compile Edit Prompt**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to stage the diff table in `/app/work/`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the source image + verbatim replacement table + typography constraints (crisp CJK strokes, level EN/ZH baseline, preserve background texture).
4. **CJK & Typo Visual QA**: Inspect the generated image for garbled strokes, tofu boxes, clipped labels, or untranslated leftovers; regenerate if any defect appears.
