# Domain Playbook — z27_nanopublications (product-arena-09-0e8befd4)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Structure assertion, provenance, and publicationInfo graphs
- Validate RDF/JSON-LD subject-predicate-object triples
- Bind DOIs and timestamps

## Edge-Case & Anti-Over-Edit Guardrails
- Negated or conditional assertions
- Missing ontology URIs
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
