# Domain Playbook — z33_academic_compliance (challenge-de9f0708)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Check IRB/ethics approval, informed consent, data/code availability, and COI statements
- Verify against raw manuscript sections
- Distinguish missing vs non-applicable

## Edge-Case & Anti-Over-Edit Guardrails
- Animal vs human ethics requirements
- Clinical trial registration gaps
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
