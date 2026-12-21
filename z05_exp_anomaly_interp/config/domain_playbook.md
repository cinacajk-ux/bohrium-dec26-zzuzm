# Domain Playbook — z05_exp_anomaly_interp (challenge-8354c69a)

## Native Input Discovery
- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv`/`.png` files.

## Core Domain Invariants
- Separate instrument/sensor artifact from genuine physical signal
- Compare robust IQR/MAD and z-score flags against baseline
- Never silently delete flagged points

## Edge-Case & Anti-Over-Edit Guardrails
- Drift trends mistaken for point outliers
- Multimodal baseline distributions
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
