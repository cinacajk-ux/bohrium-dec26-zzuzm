# Domain Playbook — z20_deep_research_synth (agent-f8fb8bda)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Decompose research question into verifiable sub-questions
- Bind every claim to verbatim quote + source_id
- Reconcile conflicting evidence explicitly

## Edge-Case & Anti-Over-Edit Guardrails
- Sparse evidence for sub-questions marked insufficient_evidence
- Circular citations
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
