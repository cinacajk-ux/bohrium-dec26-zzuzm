## Style Unification Blueprint
1. **Inventory All Figures**: Inspect every input figure (`.png`/`.jpg`/`.svg`) and record dimensions, font sizes, colors, and axis ranges.
2. **Define Canonical Style Spec**:
   - Font: `DejaVu Sans` / `Noto Sans CJK SC`, title 12pt bold, axis labels 10.5pt, ticks 9pt.
   - Palette: Okabe-Ito colorblind-safe (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`).
   - Line width: `2.0pt` data lines, `1.0pt` spines, `0.6pt` light-gray gridlines.
3. **Call Image-Editing / Vector Redraw Model**: Check `environment/resources.yaml` for the environment's image-generation/editing model; pass each figure + canonical style spec.
4. **Side-by-Side Visual QA**: Verify all output figures share identical typography, palette, and legend alignment with zero data distortion.
## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying files without modifying `/input`.
2. Run `tools/pipeline.py run` (or `engine/verifier.py --mode analyze`) and inspect `/app/work/`.
3. Preserve every `doc_id`, `sha256`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Anti-Fabrication & Zero-Forced-Defect Guardrails
- Never invent answers when evidence is absent (`insufficient_evidence`).
- Never force defect verdicts on consistent manuscripts.
- Never overwrite raw input files.
