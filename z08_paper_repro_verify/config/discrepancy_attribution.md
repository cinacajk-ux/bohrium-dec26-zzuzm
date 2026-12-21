# Discrepancy Attribution & Missing-Asset Policy

- Classify mismatches into `env`, `data`, `implementation`, or `paper_underspec`.
- Explicitly list any missing original dataset or repository commit under `uncertainties`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
