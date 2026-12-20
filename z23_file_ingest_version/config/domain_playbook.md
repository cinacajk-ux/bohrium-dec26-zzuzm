# Domain Playbook — z23_file_ingest_version (challenge-2bfd9194)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Inventory file types, sizes, hashes, and directory hierarchy
- Detect duplicate files and version diffs
- Warn explicitly on unreadable/restricted files

## Edge-Case & Anti-Over-Edit Guardrails
- Corrupted or zero-byte files
- Encoding mismatches (UTF-8 vs GBK)
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
