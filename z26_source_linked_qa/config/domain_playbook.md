# Domain Playbook — z26_source_linked_qa (challenge-80dd5ddc)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Answer strictly from local library chunks with inline [doc_id#chunk_id] citations
- Attach verbatim supporting quote
- Return insufficient_evidence when unsupported

## Edge-Case & Anti-Over-Edit Guardrails
- Multi-hop questions requiring 2+ chunks
- Adversarial questions outside library scope
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
