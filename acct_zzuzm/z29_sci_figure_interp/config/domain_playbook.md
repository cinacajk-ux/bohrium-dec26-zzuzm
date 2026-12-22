# Domain Playbook — z29_sci_figure_interp (challenge-f35e4ca5)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Inspect every panel image directly before reading summaries
- Build panel inventory (axes, units, scale, legend, error bars)
- Tag occluded/cropped regions as not_visually_resolvable

## Edge-Case & Anti-Over-Edit Guardrails
- Logarithmic axes or broken-axis panels
- Caption-vs-figure discrepancies
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
