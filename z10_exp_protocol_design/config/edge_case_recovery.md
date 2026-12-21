# Edge-Case Recovery & Partial-Result Protocol

1. **Empty or Malformed Input**: Record `status: "partial"` and list the exact file name under `uncertainties`.
2. **Unknown Units or Undefined Symbols**: Quarantine in `unknown_unit_queue` / `uncertainties` without guessing.
3. **Out-of-Domain or Cyclic Plans**: Flag explicitly and rank only feasible/valid candidates.
4. **Never Overwrite `/input`**: Write all intermediate diagnostics to `/app/work/` and final deliverable to `/app/output/result.json`.
5. **Traceability & Auditability**: Every flagged, quarantined, or rejected item must retain its exact source file, row index, and rule identifier so an independent reviewer can reproduce the decision.
6. **Contract Check**: Always run the verification command after writing `/app/output/result.json`.
