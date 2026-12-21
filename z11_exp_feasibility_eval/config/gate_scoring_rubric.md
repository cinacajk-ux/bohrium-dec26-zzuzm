# Gate Scoring Rubric (z11)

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
