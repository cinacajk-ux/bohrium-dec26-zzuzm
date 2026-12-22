# Contract Arithmetic & Stop-Rule Guide

- Sum step `cost` and `hours` deterministically; compare against `max_budget` and `max_hours`.
- Include explicit stop-rules for out-of-range intermediates.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
