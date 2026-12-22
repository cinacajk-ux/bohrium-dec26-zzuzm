---
name: zzu-ai-faithful-rewrite
description: "Rule-engine workflow for faithful de-AI academic rewriting: removing surface fluff while locking numbers, units, p-values, entities, citations, and causal polarity."
---

# Faithful De-AI Academic Rewriting (`zzu-ai-faithful-rewrite` / `ai-e194e609`)

## 0. Engineering Objective
Aggressive paraphrasing tools often corrupt scientific meaning by softening causal claims, altering sample sizes, dropping units, or swapping comparative directionality. This skill removes AI-style surface padding (*"In conclusion, it is worth noting that..."*, *"delves into"*, *"a myriad of"*) while enforcing a hard token-lock on every number, unit, statistical bound, entity, and citation.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Surface De-AI Quality (35%) | Strips hollow transitions, buzzwords, and redundant hedging |
| Numeric & Entity Lock (35%) | 100% multiset conservation of numbers, units, p-values, CI, citations |
| Causal & Scope Polarity (20%) | Preserves negation, modality (`causes` vs `correlates`), and bounds |
| Diff & Contract Gate (10%) | `verify` checks token conservation & zero fabricated claims |

## 1. Package Layout
- `config/de_ai_rewrite_playbook.md` : banned AI-buzzword replacements and tone calibration.
- `config/fidelity_lock_spec.md` : numeric, statistical, and causal-polarity lock rules.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Lock Protected Tokens
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Extract all numbers, SI units, statistical symbols (`p < 0.01`, `95% CI`, `AUC = 0.84`), proper nouns, and citation keys.

## 3. Stage B — Rewrite & Verify Fidelity
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/rewrite.json`:
- **Worked Example**:
  - *Before*: *"It is worth noting that our comprehensive investigation delves into the myriad ways in which the proposed model may possibly improve accuracy by 4.2% (p = 0.003) on Cohort A."*
  - *After*: *"The proposed model improves accuracy by 4.2% (p = 0.003) on Cohort A."*
- **Forbidden**: Dropping `(p = 0.003)`, changing `Cohort A`, or turning `improves` into `proves causation`.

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
