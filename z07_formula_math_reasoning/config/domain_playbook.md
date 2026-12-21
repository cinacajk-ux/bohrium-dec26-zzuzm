# Domain Playbook — z07_formula_math_reasoning (challenge-7c37626c)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Verify dimensional homogeneity on both sides of every equation
- Check boundary/limiting cases numerically
- Show step-by-step symbolic substitutions

## Edge-Case & Anti-Over-Edit Guardrails
- Implicit dimensionless constants
- Division by zero at singular limits
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
