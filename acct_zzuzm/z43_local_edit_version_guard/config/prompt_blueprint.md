## Localized Edit & Anti-Drift Blueprint
1. **Zone Partitioning**: Define explicit `keep_zones` (untouched panels, axes, legends, background) vs `edit_zones` bounding boxes for `v1 -> v2 -> v3`.
2. **Compile Local-Edit Spec**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to record image dimensions and `edit_zones`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the prior version image + strict local-edit prompt instructing ZERO changes outside `edit_zones`.
4. **Non-Drift Visual Diff QA**: Compare untouched regions against the prior version. If global style, fonts, or untouched panels drifted, regenerate with tighter keep-zone constraints.
