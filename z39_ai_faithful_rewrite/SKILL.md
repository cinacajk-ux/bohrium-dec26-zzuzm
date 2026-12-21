---
name: zzu-ai-faithful-rewrite
description: "Rule-engine workflow for fidelity-preserving academic rewriting of flagged .docx passages E01-E08: numeric/citation lock, status-inflation detection, and drop-in replacement + fidelity table."
---

# 保真改写：AI 特征如何改得更好 (`zzu-ai-faithful-rewrite` / `ai-e194e609`)

## 0. What this skill is for
Rewriting a flagged academic passage is not about swapping synonyms—it means restructuring sentences, cutting empty repetition, and grounding abstract phrasing while keeping 100% of the original facts, numbers, research status (`planned` vs `completed`), citations, and claim strength intact.

| Grading dimension (`T = 0.4R + 0.2V + 0.4S`) | Rule-engine protection |
| :--- | :--- |
| R1 Fact & technical fidelity (30) | R1 Numeric, unit & status lock |
| R2 Evidence & claim fidelity (25) | R2 Citation & causal-strength lock |
| R3 De-AI improvement & scope (35) | R3 E01-E08 scope lock + keep-as-is exception |
| R4 Drop-in + fidelity table (10) | R4 `audit-rewrite` diff gate |

## 1. Files in this package
- `config/rules.yaml` : E01-E08 scope rules, status-inflation patterns, and fidelity locks.
- `config/fidelity_lock_spec.md` : major fidelity violations (`R1=0, R<=40`) and keep-as-is exception.
- `config/de_ai_rewrite_patterns.md` : how to improve clarity without altering meaning.
- `tools/pipeline.py` : `scan`, `run`, `audit-rewrite`, `verify`.

## 2. Stage A — Extract E01–E08 & Build Fidelity Lock Ledger
1. Read `environment/cases/C0X/input.json` and the `.docx` manuscript.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/lock_ledger.json` to extract `E01`–`E08` from `word/document.xml`, detect language (`zh`/`en`), and lock all numbers, citations, and planned-status markers (`拟`/`计划`/`待验证`/`proposed`/`planned`).

## 3. Stage B — Five Core Rules
**R1 Edit ONLY numbered targets (`E01`–`E08`).** Unnumbered paragraphs are strictly out of scope. Match the source language (e.g., English for C03).

**R2 Keep-as-is exception.** If a target (such as C01 `E01`) already states the route and unexecuted status clearly, keeping it verbatim with an accurate explanation is valid.

**R3 Zero status or causal inflation.** Never turn `拟验证`/`proposed`/`constructed example` into `已验证`/`demonstrated`; never turn correlation into causation.

**R4 100% numeric & citation retention.** Every number, unit, `p`-value, negation/exception, and citation must remain attached to its original claim.

**R5 Deliver drop-in replacements + fidelity table.** Output per-target pasteable replacement text and a fidelity verification table under `case_id`, `result`, `evidence`, `status`, `uncertainties`.

## 4. Stage C — Audit the Rewrite
```bash
python3 tools/pipeline.py audit-rewrite --ledger /app/work/lock_ledger.json --rewrites /app/work/rewrites.json --out /app/work/audit.json
```
Confirm `dropped_numbers == []` and `status_inflations == []`.

## 5. Stage D — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 6. Worked Example (Wind-Turbine Inspection)
Target `E02`: *"In this context, it is worth noting that the proposed ultrasonic array is planned to be tested at 14.2% threshold (Li et al., 2024)."*
- `run` locks `14.2%`, `(Li et al., 2024)`, and `planned`.
- Rewritten: *"The proposed ultrasonic array will be tested at a 14.2% threshold (Li et al., 2024)."* — removes AI filler while preserving `planned` status, `14.2%`, and citation.

## 7. Checklist Before Finishing
1. Only `E01`–`E08` edited; unnumbered paragraphs untouched.
2. `audit-rewrite` reports zero dropped numbers, zero dropped citations, zero status inflation.
3. Drop-in replacements + fidelity table delivered; `verify` passed.


## Honesty & Traceability Contract
- Every claim, numeric value, and edit decision MUST trace back to an explicit file, paragraph index, or table cell in `/input`.
- Never fabricate missing figures, sample sizes, DOIs, or software checks.
- Report partial completions and unresolved ambiguities under `uncertainties` in `/app/output/result.json`.

## Output-Contract Field Reference
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | Exact case identifier from `/input/case.json` or `input.json` |
| `status` | string | `"ok"`, `"partial"`, or `"error"` |
| `result` | object | Primary deliverable (structured readings, draft, judgments, or rewrites) |
| `evidence` | array | Traceable source locators (file, paragraph, table row, or SHA-256) |
| `uncertainties` | array | Explicit gaps, missing visuals, or pending-review items |


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.

## 9. De-AI Transformation & Keep-as-Is Gate
- **Keep-as-Is Gate**: If a numbered target (`E01`–`E08`) already states the technical route, boundary, and unexecuted status clearly without hollow AI clichés, preserve it verbatim and document the rationale in the fidelity table.
- **8-Defect Structural Rewrite**: Eliminate hollow transitions (*pivotal*, *delve*, *notably*, "值得注意的是", "显而易见"), triple-parallel bloat, nominalized verbosity, and mechanical signposting by restructuring into direct subject-verb-object claims.
- **Strict Fidelity Lock**: 100% of numbers, units, citation anchors, planned/unexecuted markers (`拟`/`计划`/`proposed`), and causal strength must remain invariant.
