# Finite Parameter Domain & Cost Arithmetic

- Check every parameter against `allowed_values` or `[min, max]` bounds.
- Compute `total_cost` and `total_hours` deterministically and compare against contract ceilings.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
