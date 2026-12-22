---
name: zzu-systematic-review
description: "Rule-engine workflow for PRISMA 2020 systematic reviews: arithmetic flow conservation, PICO/PECO screening, RoB aggregation, and I^2 heterogeneity grading."
---

# Systematic Review & PRISMA 2020 (`zzu-systematic-review` / `challenge-51977f9b`)

## 0. Engineering Objective
Systematic reviews fail when PRISMA flow numbers do not add up, full-text exclusions lack explicit reasons, or high heterogeneity ($I^2 > 75\%$) is pooled with a naive fixed-effects claim. This skill enforces strict PRISMA 2020 arithmetic conservation, Risk-of-Bias (RoB) aggregation, and $I^2$ synthesis rules.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| PRISMA 2020 Flow Conservation (35%) | Exact `identified - dups == screened`, `screened - excl == full_text`, `full_text - excl_reasons == included` |
| PICO & RoB Aggregation (30%) | `low / some_concerns / high` counts |
| Heterogeneity & Synthesis (20%) | $I^2$ threshold grading (`<25%`, `25-50%`, `50-75%`, `>75%`) |
| Provenance & Delivery (15%) | Verified `result.json` + explicit `uncertainties` |

## 1. Package Layout
- `config/comprehensive_domain_ref.md` : PRISMA 2020 conservation equations and PICO/PECO criteria.
- `config/rubric_and_audit_ref.md` : RoB 2 / NOS aggregation and $I^2$ synthesis rubric.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Audit PRISMA Flow & Studies
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/prisma.json` to verify arithmetic conservation and compute RoB + $I^2$ grades.

## 3. Stage B — Verify Deliverable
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
