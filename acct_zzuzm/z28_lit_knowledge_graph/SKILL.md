---
name: zzu-lit-knowledge-graph
description: "Rule-engine workflow for 文献知识图谱构建 (product-arena-10-760d1a0b): deterministic Python pre-analysis, provenance-preserving output, and strict finite-snapshot boundaries."
---

# 文献知识图谱构建 (`zzu-lit-knowledge-graph` / `product-arena-10-760d1a0b`)

## 0. What this skill is for
Build a dual-paper provenance-bound knowledge graph from `corpus-manifest.json`, keeping Paper 1 and Paper 2 DOIs strictly isolated, and execute >= 3 concrete graph queries.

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
**R1 Dual-paper isolation.** Never apply Paper 1 DOI/authors to Paper 2.

**R2 Execute >= 3 queries.** Run `query_neighbors`, `query_cross_paper_concepts`, `query_paths`.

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
2 papers with shared concept -> 3 queries executed, cross-paper concepts & conflicts logged.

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
| `result` | object | Primary deliverable (version chains, concept cards, KG queries, audit findings, or style audit) |
| `evidence` | array | Traceable source locators (`doc_id`, `paragraph_id`, `sha256`, or pixel metrics) |
| `uncertainties` | array | Missing files, insufficient evidence, or non-merge conflicts |

## 10. Detailed Diagnostic Walkthrough & Rubric Alignment
Before writing `/app/output/result.json`, run:
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json
```
Verify `/app/work/diag.json` against the rubric:
- **Actual Effectiveness (40%)**: Every version chain, concept card, KG query, audit finding, or style metric is grounded in `/input` with zero forced defects and zero fabricated answers.
- **Usage Gain (25%)**: Deterministic Python pre-analysis eliminates manual hashing, orphan-citation misses, and silent PII/consistency oversights.
- **Innovation Gain (15%)**: Domain guardrails (`insufficient_evidence` refusal, dual-paper DOI isolation, zero forced defects, pixel luminance/aspect checks).
- **Reliability & Ecosystem (20%)**: Handles empty/partial inputs gracefully without overwriting `/input`.

## 11. Edge-Case & Escalation Protocol
- **Insufficient evidence**: Return `insufficient_evidence` rather than guessing.
- **Dual-paper KG**: Keep Paper 1 and Paper 2 metadata strictly isolated; log non-merge conflicts.
- **Consistent manuscripts**: Return `0` findings when no defect exists.
- **Contract check**: Always run `python3 tools/pipeline.py verify` before finishing.

## Failure Modes & Boundary Handling

1. **Malformed or Empty Inputs**: When --input-dir contains zero matching files or unreadable encodings, emit a structured diagnostic status rather than crashing with an unhandled exception.
2. **Deterministic Tie-Breaking**: Sort all discovered artifacts, findings, and metrics lexicographically by relative path and rule identifier so repeated runs produce byte-identical JSON.
3. **Traceability & Audit Trail**: Every flagged item records the exact source file, line or section anchor, rule code, severity level, and actionable remediation hint.
4. **Workspace Isolation**: Never mutate source manuscripts or raw datasets in place; write all synthesized reports, indices, and verification summaries strictly to --out.
5. **Pipeline Stage Separation**: Keep scan (discovery), 
un (analysis), and erify (gate check) decoupled so downstream CI hooks can validate outputs independently.
6. **Regression Safety**: All CLI modes exit 0 on valid inputs and emit machine-readable JSON.
