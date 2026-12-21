---
name: zzu-exp-feasibility-eval
description: "Rule-engine workflow for versioned experimental feasibility review: 4-state resource classification (已具备/可外协/需采购/不具备), contract arithmetic, and actionable per-version verdicts."
---

# 实验方案可行性评估 (`zzu-exp-feasibility-eval` / `challenge-2e2c5820`)

## 0. What this skill is for
A paper-ready protocol often fails in the lab because a key instrument is unavailable, a reagent lead time exceeds the project window, or ethics approval is missing. Vague conclusions like "needs further confirmation" are useless.
This skill audits all 3 versioned candidate plans against equipment, material, booking, sample, and ethics contracts, classifies every resource into the 4 official states (`已具备` / `可外协` / `需采购` / `不具备`), and outputs actionable per-version verdicts (`可行` / `有条件可行` / `暂不可行`).

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| 4-state resource audit | R1 Exact `已具备` / `可外协` / `需采购` / `不具备` |
| Time & cost arithmetic | R2 Lead-time, booking-hour & budget checks |
| Actionable verdict | R3 Concrete conditions for `有条件可行` |
| Version traceability | R4 Map every blocker to plan version & inventory line |

## 1. Files in this package
- `config/rules.yaml` : 4 resource states and 3 feasibility verdicts.
- `config/resource_four_state_spec.md` : classification rules for equipment, reagents, samples, and ethics.
- `config/verdict_and_conditions_guide.md` : turning `有条件可行` into concrete, executable conditions.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Stage A — Audit 3 Versioned Plans
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/feasibility.json` to classify every required resource into `已具备`, `可外协`, `需采购`, or `不具备`, and compute per-version verdicts.

## 3. Stage B — Four Core Rules
**R1 Exact 4-state classification.** Every resource is tagged `已具备`, `可外协`, `需采购`, or `不具备`. Never assume an unlisted item is available.

**R2 Exact verdict logic.**
- Any `不具备` or hard ethics/budget violation -> `暂不可行`.
- No `不具备`, but has `可外协` or `需采购` -> `有条件可行` (list exact conditions!).
- All `已具备` and within budget/time -> `可行`.

**R3 Map blockers to plan version & inventory line.**

**R4 Never claim actual lab bookings or ethics approvals.**

## 4. Stage C — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (Materials Lab)
3 versions: `v1` (all `已具备` -> `可行`), `v2` (TEM `可外协` -> `有条件可行`), `v3` (cryo-holder `不具备` -> `暂不可行`).

## 6. Checklist Before Finishing
1. All 3 versions evaluated with 4-state resource tags.
2. Concrete conditions listed for `有条件可行`.
3. `verify` printed `passed: true`.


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
