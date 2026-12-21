# Worked Examples, Failure Modes & Reviewer FAQ

## 1. End-to-End Walkthrough
1. **Inventory**: Run the inspection command against `/input` to list all files, tables, databases, or candidate scripts without modifying any raw input.
2. **Analyze / Run**: Execute the domain-specific engine to extract structured metrics, check domain/dimensional/DAG/condition constraints, and log diagnostics under `/app/work/`.
3. **Synthesize**: Draft the final deliverable strictly from the grounded outputs in `/app/work/`. Never invent missing measurements, unprovided figures, or unverified root causes.
4. **Verify**: Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`, then run the contract verification command to confirm `passed: true`.

## 2. Common Reviewer Rejection Reasons & How This Package Prevents Them
| Rejection Reason | Prevention Mechanism in This Package |
| :--- | :--- |
| Fabricating missing data or wet-lab causes | Explicit `uncertainties` / `[GAP]` / `unconfirmed_needs_wet_check` isolation |
| Silent coercion of missing codes or unknown units | Sentinel separation (`-999`/`NA` vs `0`) and `unknown_unit_queue` |
| Overclaiming prospective plans as observed facts | Strict separation of planning assumptions from empirical measurements |
| Unreconciled counts or out-of-domain parameters | Deterministic Python arithmetic & domain membership gates |
| Missing traceability back to source files | Mandatory `evidence` locators (file, sheet, row, or equation ID) |

## 3. Frequently Asked Questions
**Q1: What if `/input` contains conflicting metadata labels?**
Always trust the actual data files (`.csv`, `.sqlite`, `.xlsx`, `.py`, `.json`) over mistaken domain or chart-type labels, and record the discrepancy under `uncertainties`.

**Q2: What if a required resource, dataset, or derivation step is missing?**
Never guess or fill it in. Report the exact gap under `uncertainties` with `status: "partial"` or `"ok"` (depending on whether the core task can still be completed) and list what human/benchtop verification is needed.

**Q3: Can this package be reused on new cases without editing code?**
Yes. All thresholds, rules, and contract checks are parameterized by `/input/case.json` and the package configuration/checklist files.
