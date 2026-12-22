---
name: zzu-exp-feasibility-eval
description: "Rule-engine workflow scoring six feasibility gates (equipment, reagent budget, timeline, power, controls, safety) into a GO / CONDITIONAL_GO / NO_GO verdict with risk matrix and downgrade plan."
---

# Experiment Feasibility Evaluation (`zzu-exp-feasibility-eval` / `challenge-2e2c5820`)

## 0. What this skill is for
A feasibility memo fails when it argues in prose instead of testing explicit gates: an instrument range is assumed to cover the protocol, budget and calendar are eyeballed, power is never computed, and unapproved hazards are waved through.
This skill turns the plan into six numeric gates. Every gate is `pass`, `risk`, `fail` or `not_assessed`; the verdict is derived mechanically so a reviewer can see exactly which gate blocks the plan.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `FeasibilityGateEngine` scores the six gates.
- `config/rules.yaml` : thresholds: pass <= 0.90 utilisation, risk <= 1.00, fail > 1.00.
- `config/gate_scoring_rubric.md` : how each gate is scored and which gates are hard blockers.
- `config/verdict_and_downgrade_guide.md` : verdict rules and downgrade options.
- `samples/sample_input.json` : minimal plan example.

## 2. Procedure
### Step 1 - Inventory the workspace
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Confirm `case.json` and any plan files were found.
### Step 2 - Score the gates
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/gates.json
```
Read `gate_scores`, `hard_blockers`, `risk_matrix`, `downgrade_plan` and `uncertainties`.
### Step 3 - Write and verify the deliverable
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Merge the gate evidence with your narrative; `passed: true` is required.

## 3. Core rules
**R1 Equipment range is a hard gate.** A required measuring or operating range must sit inside the instrument's available range. One misfit marks the gate `risk`, a majority misfit marks it `fail` and the plan `NO_GO`.

**R2 Budget and calendar use utilisation ratios.** Utilisation = demand / capacity. Up to 0.90 passes, up to 1.00 is a risk, above 1.00 fails. Instrument booking slots are checked separately.

**R3 Power is computed, not asserted.** With effect size d the required n per group is ceil(2 * ((1.96 + 0.8416) / d)^2) for alpha 0.05 and power 0.80. Planned n below 70% of that is a fail.

**R4 Controls need both arms.** A positive and a negative (blank / vehicle) control must both be named; one of two is a `risk`.

**R5 Safety approvals are a hard gate.** Every listed hazard needs a matching approval; any unapproved hazard is a blocker regardless of other scores.

**R6 Never fill gaps.** A gate with no input is `not_assessed`. If every gate is unassessed the verdict is `INSUFFICIENT_EVIDENCE`, not GO.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id from `/input/case.json` |
| `status` | string | `completed`, `partial` or `error` |
| `go_no_go_decision` | string | `GO`, `CONDITIONAL_GO`, `NO_GO` or `INSUFFICIENT_EVIDENCE` |
| `gate_scores` | object | six gates, each with score, status, detail |
| `hard_blockers` | array | gates that alone force `NO_GO` |
| `risk_matrix` | array | gate, severity, mitigation |
| `downgrade_plan` | array | concrete scope reductions |
| `uncertainties` | array | gates that were `not_assessed` |

## 5. Worked example
Plan: budget 5000, reagents total 5600, one instrument needs 0-120 C but only 20-100 C is available.
```json
{"plan": {"budget": 5000, "reagents": [{"cost": 2800, "qty": 2}], "equipment": [{"name": "oven", "required_range": [0, 120], "available_range": [20, 100]}]}}
```
Expected engine output (abridged):
```json
{"go_no_go_decision": "NO_GO", "hard_blockers": ["equipment_range"], "gate_scores": {"reagent_cost_budget": {"score": 1.12, "status": "fail"}}}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Plan omits budget figure | Mark `reagent_cost_budget` as `not_assessed`; list it in `uncertainties` |
| Effect size unknown | Do not guess d; report power gate as `not_assessed` |
| Hazard listed without approval | Gate fails and the verdict is `NO_GO` |
| Only a negative control named | Gate is `risk`; recommend adding a positive control |
| All gates pass but one is unassessed | Verdict is `CONDITIONAL_GO`, never `GO` |
| Plan needs two instruments at once | Check booking slots; a shortage forces timeline `fail` |

## 7. Checklist before finishing
1. All six gates have a status
2. Hard blockers listed explicitly
3. Power calculation shows the formula inputs
4. Downgrade plan is concrete, not generic
5. `uncertainties` lists every unassessed gate
6. `verify` printed `passed: true`

## 8. Reference tables

### Gate Scoring Rubric (z11)

| Gate | Input keys | Pass | Risk | Fail |
| :--- | :--- | :--- | :--- | :--- |
| equipment_range | `equipment[].required_range`, `available_range` | all fit | >= 50% fit | < 50% fit |
| reagent_cost_budget | `reagents[].cost*qty`, `budget` | <= 0.90 | <= 1.00 | > 1.00 |
| timeline_booking_capacity | `timeline.required_days`, `available_days`, slots | <= 0.90 | <= 1.00 | > 1.00 or slots short |
| statistical_power_replicates | `effect_size`, `n_per_group` | n >= n_req | n >= 0.7 n_req | below |
| controls_confounders | `controls[]` | positive + negative | one of two | none |
| safety_compliance | `safety.hazards`, `approvals` | all approved | - | any unapproved |

Hard blockers: `equipment_range` and `safety_compliance`. A fail in either forces `NO_GO`.
Reading the table: a ratio is demand divided by capacity, so 1.12 means the plan needs 12% more than exists.

### Verdict and Downgrade Guide (z11)

## Verdict derivation
1. No gate assessed -> `INSUFFICIENT_EVIDENCE`.
2. A hard blocker failed -> `NO_GO`.
3. Any risk/fail on a soft gate, or any gate left unassessed -> `CONDITIONAL_GO` with the conditions listed.
4. Every gate assessed and passing -> `GO`.

## Downgrade options by gate
- Budget: drop a replicate arm, use a lower reagent grade, or run a pilot first.
- Timeline: split into two phases and reserve the bottleneck instrument first.
- Power: raise n per group, or state the larger minimal detectable effect that the current n supports.
- Controls: add the missing control before any other work.
Each option must name the gate it repairs and the residual risk it leaves.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
