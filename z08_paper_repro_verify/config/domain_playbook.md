# Domain Playbook — z08_paper_repro_verify (challenge-da62e8d4)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Verify reported metrics against recomputed script outputs within tolerance
- Audit random seed, split, and preprocessing consistency
- Classify discrepancies honestly

## Edge-Case & Anti-Over-Edit Guardrails
- Missing hyperparameter values in paper text
- Stochastic variance across seeds
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
