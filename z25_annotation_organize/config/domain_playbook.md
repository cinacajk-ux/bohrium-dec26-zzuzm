# Domain Playbook — z25_annotation_organize (challenge-c050aaed)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Preserve exact quote-to-page/paragraph anchor backlinks
- Normalize taxonomy tags across documents
- Separate direct quotes from reader commentary

## Edge-Case & Anti-Over-Edit Guardrails
- Unanchored free-text notes
- Multi-page spanning quotes
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
