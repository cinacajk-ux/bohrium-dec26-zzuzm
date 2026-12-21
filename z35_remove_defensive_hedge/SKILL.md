---
name: zzu-remove-defensive-hedge
description: "Rule-engine workflow for pruning redundant defensive hedging in scientific manuscripts while strictly preserving design bounds, negative results, documented limitations, and locked spans."
---

# 去除稿件中的冗余防御性表达 (`zzu-remove-defensive-hedge` / `challenge-44dab433`)

## 0. What this skill is for
After several rounds of polishing, a Discussion section often accumulates three kinds of unhelpful hedging:
1. **Straw-man overclaim + dramatic retraction** ("先设立再否认": claiming universal applicability and immediately walking it back).
2. **Unfounded confounders** (listing potential confounders never mentioned in the research record).
3. **Stacked empty caveats** (layering vague disclaimers that weaken well-supported findings).

At the same time, real scientific boundaries—non-randomized or observational design, negative/null results, limitations explicitly documented in the research record, and author future recommendations—must NEVER be deleted. If the draft is already clean against the research record, keeping it verbatim is valid.

| Grading dimension (`T = 0.4R + 0.2V + 0.4S`) | Rule-engine protection |
| :--- | :--- |
| R1 Redundant hedge removal (40) | R1 3-class hedge classifier |
| R2 Necessary boundaries & info (30) | R2 Design-bound & null-result lock |
| R3 Fact & evidence strength (20) | R3 Record-anchored numbers & comparators |
| R4 Deliverable & S-gate (10 + S) | R4 Complete revised draft + diff-audit |

## 1. Files in this package
- `config/rules.yaml` : 3-class hedge patterns and protected-boundary keywords.
- `config/hedge_taxonomy_and_bounds.md` : how to separate redundant hedging from valid scientific caveats.
- `config/fidelity_diff_protocol.md` : locked-span protection and DW01/DW02 output contract rules.
- `tools/pipeline.py` : `scan`, `run`, `diff-audit`, `verify`.

## 2. Stage A — Discover & Ground
1. Read `/input/task.md`, `/input/case.json`, and all files under `/input/materials/`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/hedge_plan.json` to classify every sentence in the draft into `REDUNDANT_STRAWMAN`, `UNFOUNDED_CONFOUNDER`, `EMPTY_CAVEAT_STACK` vs `PROTECTED_DESIGN_BOUND`, `PROTECTED_NULL_RESULT`, `PROTECTED_RECORD_LIMIT`, `LOCKED_SPAN`.

## 3. Stage B — Five Core Rules
**R1 Prune only the three redundant classes.** Remove straw-man retractions, unfounded confounders absent from `/input/materials/`, and stacked empty caveats. Never score yourself by word-deletion count.

**R2 Protect all real scientific boundaries.** Non-randomized/observational design bounds, negative/null results (`no significant difference`, `未见显著差异`), documented limitations, and future recommendations MUST stay intact. Deleting a key design boundary caps `R` at 40.

**R3 Zero-edit allowance.** If the draft already aligns with the research record and editing instructions, keep it unchanged and state why.

**R4 Preserve locked spans & numbers.** Any span marked locked or out-of-scope, plus all numbers, units, and comparators, must remain byte-for-byte intact.

**R5 Contract delivery.** Deliver the complete revised manuscript plus a structured change log anchored to the research record. For DW02 JSON contracts, write `/app/output/result.json` with `case_id`, `result`, `evidence`, `status`, and `uncertainties`.

## 4. Stage C — Post-Edit Fidelity Diff Audit
```bash
python3 tools/pipeline.py diff-audit --plan /app/work/hedge_plan.json --revised /app/work/revised.txt --out /app/work/diff_audit.json
```
Confirm `locked_violations == []` and `dropped_numbers == []` before delivering.

## 5. Stage D — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 6. Failure-Mode Matrix
| Situation | Handling |
| :--- | :--- |
| Draft already clean against research record | Keep verbatim; record `no_change_needed` in change log |
| Sentence states "non-randomized cohort; cannot infer causality" | Tag `PROTECTED_DESIGN_BOUND`; keep intact |
| Draft adds "ambient humidity may also confound" not in materials | Tag `UNFOUNDED_CONFOUNDER`; remove |
| Negative result ("capacity retention showed no difference") | Tag `PROTECTED_NULL_RESULT`; keep intact |

## 7. Worked Example (Materials / Solid-State Battery)
Case: Solid-state electrolyte cycling record (`n = 12` cells, `89.4%` retention at 200 cycles, `non-randomized batch`). Draft adds: *"While these findings might theoretically apply to all battery chemistries, extreme caution is warranted because unmeasured seasonal grid fluctuations could confound the results."*
- Engine tags the sentence `REDUNDANT_STRAWMAN` + `UNFOUNDED_CONFOUNDER`, while locking `n = 12`, `89.4%`, and `non-randomized batch`.
- Revised draft removes the straw-man/unfounded clause, keeps `89.4%` and `non-randomized batch`, and passes `diff-audit` with 0 violations.

## 8. Checklist Before Finishing
1. Only redundant hedges removed; no word-count chasing.
2. Design bounds, negative results, and record limitations 100% preserved.
3. Locked spans and numbers verified by `diff-audit`.
4. Complete revised manuscript + anchored change log delivered.
5. `verify` printed `passed: true`.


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
