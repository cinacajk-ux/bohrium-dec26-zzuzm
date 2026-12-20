## Style Unification Blueprint
1. **Inventory All Figures**: Inspect every input figure (`.png`/`.jpg`/`.svg`) and record dimensions, font sizes, colors, and axis ranges.
2. **Define Canonical Style Spec**:
   - Font: `DejaVu Sans` / `Noto Sans CJK SC`, title 12pt bold, axis labels 10.5pt, ticks 9pt.
   - Palette: Okabe-Ito colorblind-safe (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`).
   - Line width: `2.0pt` data lines, `1.0pt` spines, `0.6pt` light-gray gridlines.
3. **Call Image-Editing / Vector Redraw Model**: Check `environment/resources.yaml` for the environment's image-generation/editing model; pass each figure + canonical style spec.
4. **Side-by-Side Visual QA**: Verify all output figures share identical typography, palette, and legend alignment with zero data distortion.
