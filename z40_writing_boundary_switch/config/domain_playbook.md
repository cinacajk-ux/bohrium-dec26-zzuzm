# Domain Playbook — z40_writing_boundary_switch (challenge-7817b701)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Lock equations, code/identifiers, verbatim quotes, and citation keys before editing
- Log exact boundary-switch rule IDs
- Prevent mode bleed

## Edge-Case & Anti-Over-Edit Guardrails
- Inline math inside prose
- Nested quotation blocks
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
