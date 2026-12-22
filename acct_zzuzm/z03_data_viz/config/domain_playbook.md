# Domain Playbook — z03_data_viz (challenge-9562cc8d)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Match chart type to distribution and variable cardinality
- Use colorblind-safe Okabe-Ito palette and editable SVG text
- Include axis units and sample sizes

## Edge-Case & Anti-Over-Edit Guardrails
- Zero-variance columns or extreme outliers distorting linear scale
- Overlapping tick labels
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
