---
name: zzu-frontier-trend-analysis
description: "Rule-engine workflow for multi-period bibliometric frontier trend analysis: CAGR, burst z-scores, lifecycle taxonomy, and finite-corpus bounds."
---

# Frontier Trend Analysis (`zzu-frontier-trend-analysis` / `challenge-073af7d3`)

## 0. Engineering Objective
Trend reports fail when raw publication counts are mistaken for growth rates, or when a 2-paper jump in a small corpus is labeled an "explosive frontier." This skill computes exact year-by-year counts, Compound Annual Growth Rate (CAGR), and burst z-scores over `/input`, while enforcing small-sample guards and temporal-cutoff caveats.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Quantitative Trend Metrics (35%) | Exact CAGR, YoY delta, and burst z-score over `/input` |
| Lifecycle Taxonomy (25%) | `emerging / accelerating / plateauing / declining` |
| Finite-Corpus & Cutoff Guards (25%) | Minimum base-count guard (`n_start >= 3`) & partial-year flag |
| Evidence & Delivery (15%) | Year-indexed counts + `uncertainties` in `result.json` |

## 1. Package Layout
- `config/burst_and_cagr_rubric.md` : CAGR formula, burst z-score, and lifecycle thresholds.
- `config/finite_corpus_bounds.md` : small-N guards, partial-year truncation, and venue-bias rules.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Ingest & Normalize Corpus Years
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Deduplicate records by DOI/title and bucket by publication year. Flag any incomplete terminal year (e.g. partial 2026) so it is excluded from annualized CAGR.

## 3. Stage B — Compute Trends & Lifecycle Labels
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/trends.json`:
- **CAGR**: `(N_end / max(N_start, 1)) ** (1 / span_years) - 1`, annotated with `low_base_warning` whenever `N_start < 3`.
- **Burst z-score**: `(N_recent - mean_baseline) / max(std_baseline, 1e-6)`.
- **Lifecycle**:
  - `emerging`: low early base (`< 5`), positive recent burst (`z >= 1.5`).
  - `accelerating`: `N_start >= 5`, `CAGR >= 20%`, sustained positive slope.
  - `plateauing`: `|CAGR| < 10%` over the last 3 full years.
  - `declining`: `CAGR <= -15%` and negative recent YoY delta.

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
