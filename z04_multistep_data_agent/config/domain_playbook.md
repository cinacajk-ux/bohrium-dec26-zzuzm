# Domain Playbook — z04_multistep_data_agent (agent-6aefb2fd)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Log input->output schema at every pipeline stage
- Validate intermediate invariants before downstream modeling
- Preserve deterministic seed

## Edge-Case & Anti-Over-Edit Guardrails
- Missing intermediate columns or schema drift
- Partial stage failure recovery
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
