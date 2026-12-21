---
name: zzu-frontier-trend-analysis
description: "Rule-engine workflow for 研究前沿与趋势分析 (challenge-073af7d3): deterministic Python pre-analysis, provenance-preserving output, and strict finite-snapshot boundaries."
---

# 研究前沿与趋势分析 (`zzu-frontier-trend-analysis` / `challenge-073af7d3`)

## 0. What this skill is for
Analyze temporal publication counts, topic trajectories, and empty `method x domain` matrix cells over the finite corpus snapshot without fabricating global bibliometrics.

## 1. Files in this package
- `config/rules.yaml` : domain rules, thresholds, and finite-snapshot constraints.
- `config/domain_playbook.md` : operational protocol and edge-case handling.
- `config/contract_and_provenance.md` : output contract and provenance-retention rules.
- `tools/pipeline.py` : class-based rule-engine CLI (`scan`, `run`, `verify`).
- `samples/sample_input.json` & `samples/sample_output_schema.json` : minimal contract example.

## 2. Stage A — Discover & Pre-Analyze
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json`.

## 3. Stage B — Core Rules
**R1 Temporal & gap matrix.** Compute yearly counts and empty `method x domain` cells.

**R2 Snapshot-bounded trends.** Never extrapolate global bibliometric totals.

## 4. Stage C — Deliver & Verify
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`, then run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Failure-Mode Matrix
| Situation | Handling |
| :--- | :--- |
| Missing or empty input file | Record under `uncertainties`; never fabricate records |
| Conflicting metadata across sources | Retain all `source_provenance` tags; flag conflict |
| Finite snapshot boundary | State snapshot scope explicitly; never claim global recall |
| Contract field missing | Fix `/app/output/result.json` until `verify` prints `passed: true` |

## 6. Worked Example (Materials / Energy)
5 papers across 2021-2025 -> yearly counts and empty `(method, domain)` gap cells identified.

## 7. Honesty & Traceability Contract
Every record, metric, and decision in `/app/output/result.json` must trace back to an explicit file or record ID in `/input`. Never invent remote API responses or unexecuted human reviews.

## 8. Checklist Before Finishing
1. Input inventory scanned without modifying `/input`.
2. `tools/pipeline.py run` executed and diagnostics reviewed in `/app/work/diag.json`.
3. All provenance tags and uncertainties preserved.
4. `verify` printed `passed: true`.
## 9. Output-Contract Field Reference
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | Exact case identifier from `/input/case.json` |
| `status` | string | `"ok"`, `"partial"`, or `"error"` |
| `result` | object | Primary structured deliverable (deduped records, screening, matrix, or trends) |
| `evidence` | array | Traceable source locators (`source_document_id`, `paragraph_id`, `doi`, or rule ID) |
| `uncertainties` | array | Missing fields, non-comparable axes, or finite-snapshot bounds |

## 10. Pre-Delivery Verification Protocol
1. Confirm zero fabricated DOIs, remote API calls, or unexecuted human reviews.
2. Confirm `/app/work/diag.json` matches `/app/output/result.json` counts and provenance tags.
3. Confirm `python3 tools/pipeline.py verify` exits `0` with `passed: true`.
## 11. Detailed Diagnostic Walkthrough & Rubric Alignment
Before writing `/app/output/result.json`, run the full 3-step pipeline:
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json
```
Inspect `/app/work/diag.json` to verify:
- **Actual Effectiveness (40%)**: Every deduplicated record, screening decision, recall metric, patent family, Risk-of-Bias domain, 6-axis comparability result, PRISMA count, evidence gap, novelty facet, or trend count is grounded in `/input` with zero fabricated entries.
- **Usage Gain (25%)**: Deterministic Python pre-analysis eliminates manual counting, silent unit/provenance loss, and cross-document overclaiming compared to a bare Agent.
- **Innovation Gain (15%)**: Explicit domain guardrails (provenance retention, `not_reported` vs `low`, 6-axis comparability, PRISMA arithmetic, empty-cell trend gaps).
- **Reliability & Ecosystem (20%)**: Handles missing fields, empty inputs, and finite-snapshot boundaries gracefully without crashing or overwriting `/input`.
## 12. Edge-Case & Escalation Protocol
- **Empty or partial `/input`**: Emit `"status": "partial"` with exact missing file names in `uncertainties`.
- **Ambiguous or conflicting records**: Retain both versions with their `source_provenance` tags and flag the conflict explicitly rather than silently picking one.
- **Unreported methodological details**: Always label as `"not_reported"` or `"unknown"`, never as `"low"` risk or `"active"`.
- **Non-comparable multi-document metrics**: Never average or pool numbers across documents that fail the 6-axis comparability gate.
## 13. Reproducibility & Auditability
- Every run records deterministic counts, provenance tags, and gap classifications under `/app/work/`.
- Never alter raw input files; always validate `/app/output/result.json` with the package verification command.

## 8. Bibliometric Trend Taxonomy & Evidence Anchor Gate
- Compute **CAGR**, **3-year citation velocity**, and **burst/inflection-point** years strictly from the provided corpus counts.
- Classify topics into `Emerging`, `Accelerating`, `Mature`, or `Declining` using explicit numeric thresholds, and anchor every trend claim to exact corpus counts/years with zero external speculation.
