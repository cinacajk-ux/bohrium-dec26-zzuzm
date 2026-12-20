# Domain Playbook — z35_remove_defensive_hedge (challenge-44dab433)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Remove stacked defensive hedges and empty throat-clearing
- Preserve genuine sample-size, method, and statistical caveats intact
- Maintain exact numeric values

## Edge-Case & Anti-Over-Edit Guardrails
- Legitimate uncertainty bounds mistaken for hedging
- Over-assertive rewrites
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
