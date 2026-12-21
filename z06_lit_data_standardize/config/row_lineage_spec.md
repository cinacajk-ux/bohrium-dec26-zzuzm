# Row-Level Rule-ID Changelog Specification

- `U1`: Reversible unit conversion applied (`raw_value`, `raw_unit`, `factor`, `std_value`, `std_unit`).
- `D1`: True duplicate extraction merged (same `paper_id + condition + metric`).
- `Q1`: Unknown unit quarantined.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
