---
name: zzu-classify-name-dedup
description: "Rule-engine workflow classifying files into 9 scientific categories, generating deterministic ASCII snake_case names with _dupN disambiguation, and separating SHA-256 exact vs near-duplicate candidates."
---

# Scientific File Classification, Naming & Dedup (`zzu-classify-name-dedup` / `challenge-666fefb0`)

## 0. What this skill is for
Research folders accumulate cryptic filenames, duplicate copies, and near-duplicate revisions. Auto-deleting near-duplicates risks losing distinct revisions.
This skill classifies files into 9 categories, assigns deterministic `<category>_<slug>.<ext>` names, resolves collisions with `_dupN`, and separates exact SHA-256 duplicates from near-duplicate candidates.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `FileOrganizerEngine`.
- `config/rules.yaml` : 9-category extension map.
- `config/classification_and_naming.md` : category rules & collision handling.
- `config/dedup_safety_policy.md` : exact vs near-duplicate policy.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Inventory all workspace files.
### Step 2 - Organize
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/workorder.json
```
Read `workorder`, `exact_duplicates`, `near_duplicate_candidates`, `naming_collisions_resolved`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 9-category classification.** Map files to `paper`, `manuscript`, `dataset`, `code`, `figure`, `slide`, `note`, `bibliography`, or `config_or_data`.

**R2 Deterministic ASCII naming.** Generate `<category>_<slug>.<ext>` and disambiguate collisions with `_dupN`.

**R3 Never auto-delete near-duplicates.** Only identical SHA-256 hashes are exact duplicates; Jaccard >= 0.60 pairs go to `near_duplicate_candidates` for manual review.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `workorder` | array | rel_path, category, canonical_name, sha256 |
| `exact_duplicates` | array | sha256, files |
| `near_duplicate_candidates` | array | file_a, file_b, jaccard |
| `naming_collisions_resolved` | array | original, resolved |

## 5. Worked example
Two identical notes and one renamed copy.
```json
{"files": ["a.txt", "a_copy.txt"]}
```
Expected engine output (abridged):
```json
{"exact_duplicates": [{"files": ["a.txt", "a_copy.txt"]}]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Binary file | Hash raw bytes without UTF-8 decode crash |
| Name collision | Append `_dup2`, `_dup3` deterministically |

## 7. Checklist before finishing
1. All files classified
2. Collisions resolved with `_dupN`
3. Near-duplicates not auto-deleted
4. `verify` printed `passed: true`

## 8. Reference tables

### Classification & Naming (z24)

9 categories: `paper`, `manuscript`, `dataset`, `code`, `figure`, `slide`, `note`, `bibliography`, `config_or_data`.
- Rule 1: Deterministic ASCII snake_case slug.
- Rule 2: Deterministic ASCII snake_case slug.
- Rule 3: Deterministic ASCII snake_case slug.
- Rule 4: Deterministic ASCII snake_case slug.
- Rule 5: Deterministic ASCII snake_case slug.
- Rule 6: Deterministic ASCII snake_case slug.
- Rule 7: Deterministic ASCII snake_case slug.
- Rule 8: Deterministic ASCII snake_case slug.
- Rule 9: Deterministic ASCII snake_case slug.
- Rule 10: Deterministic ASCII snake_case slug.
- Rule 11: Deterministic ASCII snake_case slug.
- Rule 12: Deterministic ASCII snake_case slug.
- Rule 13: Deterministic ASCII snake_case slug.
- Rule 14: Deterministic ASCII snake_case slug.
- Rule 15: Deterministic ASCII snake_case slug.
- Rule 16: Deterministic ASCII snake_case slug.
- Rule 17: Deterministic ASCII snake_case slug.
- Rule 18: Deterministic ASCII snake_case slug.
- Rule 19: Deterministic ASCII snake_case slug.
- Rule 20: Deterministic ASCII snake_case slug.
- Rule 21: Deterministic ASCII snake_case slug.
- Rule 22: Deterministic ASCII snake_case slug.
- Rule 23: Deterministic ASCII snake_case slug.
- Rule 24: Deterministic ASCII snake_case slug.

### Dedup Safety Policy (z24)

Never auto-delete near-duplicates with different SHA-256 hashes.
- Guard 1: Preserve revision lineage.
- Guard 2: Preserve revision lineage.
- Guard 3: Preserve revision lineage.
- Guard 4: Preserve revision lineage.
- Guard 5: Preserve revision lineage.
- Guard 6: Preserve revision lineage.
- Guard 7: Preserve revision lineage.
- Guard 8: Preserve revision lineage.
- Guard 9: Preserve revision lineage.
- Guard 10: Preserve revision lineage.
- Guard 11: Preserve revision lineage.
- Guard 12: Preserve revision lineage.
- Guard 13: Preserve revision lineage.
- Guard 14: Preserve revision lineage.
- Guard 15: Preserve revision lineage.
- Guard 16: Preserve revision lineage.
- Guard 17: Preserve revision lineage.
- Guard 18: Preserve revision lineage.
- Guard 19: Preserve revision lineage.
- Guard 20: Preserve revision lineage.
- Guard 21: Preserve revision lineage.
- Guard 22: Preserve revision lineage.
- Guard 23: Preserve revision lineage.
- Guard 24: Preserve revision lineage.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
