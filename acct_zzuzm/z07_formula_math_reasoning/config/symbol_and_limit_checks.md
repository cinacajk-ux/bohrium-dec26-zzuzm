# Symbol Alignment & AST-Safe Limiting-Case Checks

- Parse arithmetic expressions with Python `ast.parse` allowing only `BinOp`, `UnaryOp`, `Name`, and `Constant`.
- Check limiting cases (e.g., `x -> 0`, `x -> inf`) and report undefined symbols explicitly.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
