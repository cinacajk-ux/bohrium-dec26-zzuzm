---
name: zzu-classify-name-dedup
description: "Rule-engine workflow for deterministic file classification, canonical naming, SHA-256 exact dedup, and non-destructive near-duplicate quarantine."
---

# Classify, Name & Deduplicate (`zzu-classify-name-dedup` / `challenge-666fefb0`)

## 0. Engineering Objective
Automated file organization fails when fuzzy title matches trigger silent deletions, or when inconsistent filenames break downstream pipelines. This skill enforces a deterministic taxonomy, canonical slug naming (`YYYY_Author_ShortTitle_vN.ext`), exact SHA-256 deduplication, and non-destructive quarantine for near-duplicates.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Taxonomy & Naming (35%) | Deterministic category rules + ASCII slug grammar |
| Exact vs Near-Dedup Safety (35%) | SHA-256 exact match vs quarantine-only fuzzy match |
| Rollback & Manifest Integrity (20%) | `old_path -> new_path` reversible JSON manifest |
| Delivery Contract (10%) | Validated `result.json` + zero unconfirmed deletes |

## 1. Package Layout
- `config/classification_and_naming.md` : category rules and canonical filename grammar.
- `config/dedup_safety_policy.md` : SHA-256 exact dedup vs near-duplicate quarantine policy.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Inventory & Hash
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Compute SHA-256, byte size, extension, and normalized title/DOI tokens for every file.

## 3. Stage B — Classify, Rename & Deduplicate
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/plan.json`:
1. **Canonical Naming**: `YYYY_FirstAuthor_ShortSlug_vN.ext` (lowercase/ASCII-safe slug, max 60 chars, collision suffix `_v2`, `_v3`).
2. **Exact Duplicates**: Identical SHA-256 -> keep canonical path, mark secondary copy `exact_duplicate` with `keep_ref`.
3. **Near-Duplicates**: Same DOI or title similarity `>= 0.85` with different SHA-256 -> **NEVER delete**; route to `quarantine_review` with byte/page diff.

## 4. Stage C — Verify Deliverable
Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.
## 6. Output Contract & Schema
Every run must emit `/app/output/result.json` conforming to:
- `case_id` (`string`): exact match to `/input/case.json` `case_id`.
- `status` (`string`): `"ok"`, `"partial"`, or `"error"`.
- `result` (`object`): primary structured deliverable for this challenge.
- `evidence` (`array`): verifiable pointers (`file`, `line` / `section`, `sha256` or `id`) grounded in `/input`.
- `uncertainties` (`array`): explicit missing inputs, unverified assumptions, or boundary caveats.

## 7. Edge-Case Recovery & Provenance Protocol
| Failure Mode | Detection Signal | Required Recovery |
| :--- | :--- | :--- |
| Missing `/input` field | `scan` reports absent key or empty list | Set `status: "partial"`, log exact missing key in `uncertainties` |
| Conflicting source values | Two input records disagree on metric/date | Preserve both values with source pointers; never average silently |
| Out-of-scope citation | Reference ID not found in `scan.json` | Strip ungrounded citation and re-run `verify` |

## 8. Pre-Delivery Gate
1. Confirm `/app/work/` contains intermediate audit logs (`scan.json` and run output).
2. Confirm `/app/output/result.json` passes `tools/pipeline.py verify` with exit code `0`.
3. Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
## 9. Deterministic Audit Checklist
- [ ] All `/input` artifacts hashed and indexed in `/app/work/scan.json`
- [ ] Domain-specific invariants checked and logged in `/app/work/`
- [ ] Every numeric value and identifier traceable to `/input`
- [ ] `tools/pipeline.py verify` exited with status `0`
## 10. Traceability, Provenance & Reproducibility Standards
- Every numerical claim, metric, identifier, or classification label in `/app/output/result.json` must map back to a concrete file path, record ID, or SHA-256 digest recorded in `/app/work/scan.json`.
- Intermediate artifacts (`scan.json`, domain analysis JSON, and `verify.json`) must remain in `/app/work/` so an independent reviewer can audit every step without re-running from scratch.
- When `/input` omits required baselines, splits, or metadata, never interpolate or extrapolate from memory: set `status: "partial"` and document the exact gap in `uncertainties`.
- Before final delivery, confirm that no temporary files, binary caches, or unverified assertions leak into `/app/output/result.json`.

### Quick Troubleshooting Matrix
| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `verify` exits `1` | `case_id` mismatch or invalid `status` | Align `case_id` with `/input/case.json` and use `ok/partial/error` |
| Empty `evidence` array | Identifiers not linked to `scan.json` | Populate `file` and `id`/`section` pointers for every claim |
| Unexplained `partial` | Missing `uncertainties` explanation | Add explicit missing-field or boundary note to `uncertainties` |
