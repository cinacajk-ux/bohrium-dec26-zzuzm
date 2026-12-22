---
name: zzu-remove-defensive-hedge
description: "Rule-engine workflow for removing empty defensive hedging from academic prose while locking all numbers, units, and load-bearing scientific bounds."
---

# Remove Defensive Hedging (`zzu-remove-defensive-hedge` / `challenge-44dab433`)

## 0. Engineering Objective
Automated style editors often strip real scientific caveats (sample size limits, confidence intervals, exclusion criteria) alongside empty defensive padding ("it is worth noting that although our study has numerous limitations..."). This skill separates **removable defensive hedges** from **load-bearing scientific bounds**, locks every numeric/unit/entity token, and verifies fidelity via diff checks.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Hedge Removal Accuracy (40%) | Targeted removal of empty caveats & apologetic fillers |
| Bound & Number Preservation (35%) | Token-level lock on numbers, units, p-values, CI, scope |
| Meaning & Tone Fidelity (15%) | Zero fabricated claims; crisp declarative academic voice |
| Diff & Contract Verification (10%) | `verify` mode checks token conservation & clean output |

## 1. Package Layout
- `config/hedge_vs_bound_rules.md` : taxonomy of removable hedges vs protected scientific bounds.
- `config/number_lock_spec.md` : numeric, statistical, and entity-lock verification rules.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Tokenize & Lock Protected Spans
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Lock all numbers, percentages, p-values, confidence intervals, sample sizes (`n = 340`), units, and explicit exclusion/scope clauses.

## 3. Stage B — Rewrite & Fidelity Diff
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/rewrite.json`:
- **Remove**: Empty throat-clearing (*"It is worth noting that..."*, *"Although our study has several limitations..."*, *"may possibly suggest"*).
- **Preserve**: Grounded caveats (*"observed only in patients >= 65 years"*, *"95% CI: 1.12-1.84"*, *"single-center retrospective design"*).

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
