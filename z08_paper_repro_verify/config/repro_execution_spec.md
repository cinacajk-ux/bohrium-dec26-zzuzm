# Candidate Script Execution & Environment Snapshot

- Execute each candidate `.py` file in `/input` with `subprocess.run(..., timeout=30)` and parse JSON stdout.
- Record `python_version` and `platform` in the reproducibility report.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
