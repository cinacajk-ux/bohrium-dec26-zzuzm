---
name: zzu-paper-repro-verify
description: "Rule-engine workflow for paper reproduction verification: environment/seed lock audit, reported-vs-reproduced metric tolerance, and root-cause attribution."
---

# Paper Reproduction Verification (`zzu-paper-repro-verify` / `challenge-da62e8d4`)

## 0. Engineering Objective
Reproduction audits fail when reviewers declare "reproduced" without checking random seeds or dependency locks, or blame the code when a dataset split is missing. This skill audits environment/seed locks, computes exact `abs_diff` and `rel_diff_pct` against reported metrics, and assigns a structured root-cause classification.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Environment & Seed Lock (25%) | Checks runtime, dependency lockfile, and `random_seed` |
| Metric Tolerance Table (35%) | Exact `abs_diff`, `rel_diff_pct`, and `within_tol` |
| Root-Cause Attribution (25%) | `full_repro / partial_repro / non_repro_*` |
| Provenance & Delivery (15%) | Verified `result.json` + explicit `uncertainties` |

## 1. Package Layout
- `config/repro_execution_spec.md` : environment lock and metric tolerance rules.
- `config/discrepancy_attribution.md` : 5-class root-cause attribution taxonomy.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Audit Environment & Seed Controls
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Verify whether runtime version, dependency lockfile, and random seed are pinned.

## 3. Stage B — Metric Comparison & Attribution
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/repro.json` to compute per-metric drift and classify the outcome into `full_repro`, `partial_repro_minor_drift`, `non_repro_missing_data`, `non_repro_env_mismatch`, or `non_repro_code_bug`.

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
