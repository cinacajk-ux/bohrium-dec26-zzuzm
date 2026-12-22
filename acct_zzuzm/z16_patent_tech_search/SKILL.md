---
name: zzu-patent-tech-search
description: "Rule-engine workflow for patent technology search: IPC/CPC parsing, patent-family deduplication, independent claim feature-decomposition, and FTO risk grading."
---

# Patent Technology Search & FTO Audit (`zzu-patent-tech-search` / `challenge-ad3e9357`)

## 0. Engineering Objective
Patent landscaping fails when family members are double-counted, expired patents are flagged as active blockers, or claim coverage is judged from abstracts alone. This skill parses IPC/CPC codes, groups records by priority/family ID, decomposes independent claims against target technical features (`covered / partial / missing`), and assigns calibrated Freedom-to-Operate (FTO) risk grades.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| IPC/CPC & Family Grouping (25%) | Regex IPC/CPC extraction + `family_id` deduplication |
| Claim Feature Matrix (35%) | Independent-claim element matching (`covered/partial/missing`) |
| Legal Status & FTO Risk (25%) | `granted/pending/expired/withdrawn` -> `high/medium/low/clear_expired` |
| Provenance & Delivery (15%) | Zero fabricated patent numbers; verified `result.json` |

## 1. Package Layout
- `config/comprehensive_domain_ref.md` : IPC/CPC taxonomy and patent-family deduplication rules.
- `config/rubric_and_audit_ref.md` : independent-claim decomposition and FTO risk matrix.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Ingest & Deduplicate Families
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Group counterpart filings sharing `family_id` or `priority_id` so a single invention is not counted multiple times across jurisdictions.

## 3. Stage B — Claim Decomposition & FTO Grading
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/patents.json`:
- **Claim Matrix**: Compare each target technical feature against independent claim 1 (`covered`, `partial`, `missing`).
- **FTO Risk**:
  - `clear_expired`: `expired` or `withdrawn` (free to operate, still valid prior art).
  - `high`: `granted` and `coverage_ratio >= 0.80`.
  - `medium`: `0.50 <= coverage_ratio < 0.80` or `pending` application.
  - `low`: `coverage_ratio < 0.50`.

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
