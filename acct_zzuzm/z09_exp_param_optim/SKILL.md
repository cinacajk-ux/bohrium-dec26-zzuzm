---
name: zzu-exp-param-optim
description: "Rule-engine workflow for bounded experimental parameter optimization: validating 3 versioned candidate plans against finite parameter domains, prospective cost/booking contracts, and real arithmetic."
---

# 实验参数优化建议 (`zzu-exp-param-optim` / `challenge-ec02b694`)

## 0. What this skill is for
Experimental parameter optimization fails when an Agent proposes parameter values outside the finite allowed domain, miscalculates total reagent/booking cost, or claims measured future responses for a planning scenario.
This skill validates all 3 versioned candidate plans against the finite parameter domain and prospective resource/price/booking contracts, performs exact arithmetic, and ranks feasible plans.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| Finite domain validity | R1 Strict domain membership check |
| Cost & booking arithmetic | R2 Exact run-count, cost, and hour arithmetic |
| 3-version comparison | R3 Constraint-aware Pareto ranking |
| Planning honesty | R4 Never claim measured future responses or real vendor quotes |

## 1. Files in this package
- `config/rules.yaml` : finite-domain rules and contract-ceiling checks.
- `config/domain_and_cost_spec.md` : parameter-domain validation and cost/booking arithmetic.
- `config/planning_honesty_policy.md` : prospective planning vs actual lab execution boundaries.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Validate 3 Versioned Candidate Plans
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/optim_audit.json` to check finite domain membership, compute exact cost/booking totals against contract ceilings, and rank valid plans.

## 3. Stage B — Four Core Rules
**R1 Finite parameter domains.** Every parameter in each candidate plan MUST lie within its declared finite domain (`allowed_values` or `[min, max]`).

**R2 Exact contract arithmetic.** Compute `total_cost = runs * cost_per_run` and `total_hours = runs * hours_per_run`; flag any exceedance of `max_budget` or `max_hours`.

**R3 Compare all 3 versions.** Rank feasible plans first, then trade off runs/cost against coverage.

**R4 Never claim measured future responses.** Planning scenarios are prospective; never state unmeasured outcomes as observed facts.

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Chemical Engineering)
Case: 3 plans (`v1`: valid & within budget; `v2`: temperature `950 C` outside `[200, 800]`; `v3`: cost `6000 > 5000`). `run` flags `v2` (`domain_violation`) and `v3` (`budget_exceeded`), ranking `v1` #1.

## 6. Checklist Before Finishing
1. All 3 versioned plans checked against finite domains.
2. Exact cost and booking arithmetic verified.
3. Zero claims of measured future responses.
4. `verify` printed `passed: true`.


## Output Contract & Traceability
Every run must emit `/app/output/result.json` containing `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- `evidence`: list exact file paths, row indices, or equation IDs supporting each result.
- `uncertainties`: list missing inputs, unconfirmed hypotheses, or out-of-scope items honestly.

## Edge-Case & Escalation Matrix
| Edge Case | Detection Signal | Required Action |
| :--- | :--- | :--- |
| Missing input file | `scan.json` count == 0 | Record under `uncertainties`; do not fabricate |
| Conflicting metadata | File content != label | Trust actual file content |
| Out-of-domain value | Domain validator fails | Flag explicitly; never silently clamp |


## Pre-Delivery Domain Verification Notes
- Confirm every computed statistic, domain check, or classification traces directly to `/input` files.
- Confirm zero fabricated measurements, zero unconfirmed root causes, and zero out-of-domain parameters.
- Confirm `/app/output/result.json` includes `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Confirm all intermediate artifacts remain under `/app/work/` and never overwrite raw inputs.


## Reproducibility & Audit Trail
- Record the exact input file names, row/sheet counts, and any skipped or quarantined records under `/app/work/`.
- Preserve all units, precision, and confidence/uncertainty bounds verbatim from the source materials.
- Verify that every claim in `result` has a matching entry in `evidence`, and every missing or ambiguous item is listed in `uncertainties`.
- Confirm the final `/app/output/result.json` passes the contract check before finishing.
## Concrete Diagnostic Walkthrough & Expected Output
When invoked on a real case in `/input`, `tools/pipeline.py run` writes structured diagnostics under `/app/work/` before you draft `/app/output/result.json`:
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Always inspect `/app/work/diag.json` first: every flagged anomaly, quarantined unit, dimensional mismatch, tolerance exceedance, or out-of-domain parameter must be carried into `/app/output/result.json` under `evidence` and `uncertainties` without silent coercion.
