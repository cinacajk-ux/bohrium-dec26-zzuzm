## Directed-Edge & Layout Reflow Blueprint
1. **Verbatim Node & Edge Inventory**: List every node label verbatim and build a numbered edge table `[E1: Source -> Target (label)]`.
2. **Compile Prompt**: Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json` to inspect image dimensions and stage `/app/work/prompt_spec.json`.
3. **Call Raster Image-Editing Model**: Check `environment/resources.yaml` for the environment's image-generation/editing tool/API. Pass the source diagram image + target orientation + verbatim node list + `[E1..En]` edge list + negative constraints (`do NOT reverse any arrow`, `do NOT overlap boxes or text`).
4. **Mandatory 3-Iteration Visual QA Loop**: Inspect the generated PNG/JPG! Verify EVERY arrowhead tip and direction against `[E1..En]`. Regenerate (up to 3x) if ANY arrow is reversed, floating, or labels collide.
5. **Deliver**: Save ONLY the verified final raster diagram image + modification log + `/app/output/result.json` (never dump a toy SVG into `/app/output/`).
