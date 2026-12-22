---
name: zzu-topic-novelty-eval
description: "Rule-engine workflow for 5-axis research topic novelty evaluation, prior-art overlap matrix, and strict local-corpus provenance."
---

# Topic Novelty Evaluation (`zzu-topic-novelty-eval` / `challenge-041f89c5`)

## 0. Engineering Objective
Novelty assessment fails when reviewers confuse surface-level keyword differences with genuine scientific contribution, or cite external papers not present in the evaluation corpus. This skill decomposes a proposed topic along 5 orthogonal axes, maps overlap against every prior-art record in `/input`, and produces an evidence-locked novelty verdict.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| 5-Axis Novelty Decomposition (35%) | Problem, mechanism, regime/data, theory, empirical gain |
| Prior-Art Overlap Matrix (30%) | Explicit `direct / incremental / orthogonal / contradicting` tags |
| Corpus-Boundary Provenance (20%) | Zero citations outside `/input` manifest |
| Structured Delivery (15%) | `result.json` with `evidence` anchors & `uncertainties` |

## 1. Package Layout
- `config/novelty_dimensions.md` : 5-axis scoring rubric and novelty-tier definitions.
- `config/prior_overlap_rules.md` : overlap classification rules and local-corpus boundary policy.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Index Local Corpus & Proposal
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Extract the candidate proposal (objective, method, dataset, claims) and build a closed manifest of all prior-art documents in `/input`.

## 3. Stage B — Five-Axis Overlap & Novelty Audit
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/novelty.json`:
1. **Problem Formulation**: Is the task or constraint genuinely new, or a minor re-labeling of an existing benchmark?
2. **Mechanism / Method**: Does the proposed architecture/algorithm introduce a non-trivial structural change?
3. **Data / Regime**: Does it operate on a previously unaddressed scale, modality, or physical regime?
4. **Theoretical Guarantee**: Are new bounds, convergence rates, or identifiability results proved?
5. **Empirical Gain**: Are improvements demonstrated with proper baselines and ablation controls?

## 4. Strict Local-Corpus Rule
- **NEVER** invent DOIs, author names, or baselines not present in `/input`.
- If the corpus lacks a key baseline needed to judge uniqueness, record it in `uncertainties` and cap confidence accordingly.

## 5. Stage C — Verify Deliverable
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
