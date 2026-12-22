# Scope Boundaries & Anti-Fabrication Reference

## 1. Strict Input Grounding
- Read `/input/case.json`, `/input/task.md`, and all accompanying data files (`.csv`, `.sqlite`, `.xlsx`, `.py`, `.json`) before drawing conclusions.
- Never invent missing measurements, wet-lab root causes, unprovided figures, or unverified citations.

## 2. Clean Separation of Work vs. Delivery
- Store all intermediate diagnostics, manifests, and audit logs under `/app/work/`.
- Deliver the final structured contract JSON in `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Never modify or overwrite files inside `/input`.

## 3. Honesty & Reproducibility
- Report partial completions, missing assets, and tolerance exceedances transparently in `uncertainties`.

## 4. Contract Verification
- Always run `verify` (for `zzu-zm`) or `--mode check` (for `lzy`) after writing `/app/output/result.json` to confirm `passed: true`.
