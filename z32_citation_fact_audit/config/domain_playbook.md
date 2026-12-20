# Domain Playbook — z32_citation_fact_audit (challenge-cbe96f01)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Verify every in-text citation against reference list and source facts
- Flag misattributed claims, swapped numbers, or orphan citations
- Never fabricate missing DOIs

## Edge-Case & Anti-Over-Edit Guardrails
- Secondary citations misrepresenting primary paper
- Year/author mismatches
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
