# Domain Playbook — z22_frontier_trend_analysis (challenge-073af7d3)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Distinguish real inflection points from random yearly noise
- Note publication-caliber effects (preprint vs journal)
- Prove research gaps via exclusion criteria

## Edge-Case & Anti-Over-Edit Guardrails
- Small-N recent years appearing as artificial decline
- Topic split/merge drift
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
