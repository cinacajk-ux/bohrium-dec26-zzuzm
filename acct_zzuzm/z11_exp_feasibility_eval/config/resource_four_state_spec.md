# 4-State Resource Classification Specification

- `已具备`: Present in local inventory and available within booking window.
- `可外协`: Unavailable locally, but available via external core facility / CRO.
- `需采购`: Must be purchased; check lead time against project deadline.
- `不具备`: Unavailable locally, cannot be outsourced/purchased in time, or blocked by ethics/safety.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
