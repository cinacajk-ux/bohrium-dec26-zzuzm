# Harbor Runtime Contract & Execution Budget Reference

- **Mount Path**: `/skills/weekly-skill` (read-only skill bundle)
- **Input Path**: `/input/case.json` and `/input/task.md` (plus case-specific `.csv`, `.sqlite`, `.xlsx`, `.py`, `.json`)
- **Scratch Path**: `/app/work/` (all intermediate diagnostics, logs, and audits)
- **Delivery Path**: `/app/output/result.json` (final structured contract deliverable)
- **Execution Budget**: 64 model requests, 900 seconds, 16,384 tokens per response
- **Bundle Limits**: <= 50 UTF-8 text files, <= 500 KB per file, <= 2 MB total, zero symlinks, zero binary artifacts


## Error-Handling & Partial-Result Protocol
- Save honest partial deliverables early under `/app/work/` and update `/app/output/result.json` incrementally.
- If a sub-step fails due to missing or malformed input, record `"status": "partial"` and list the exact failing file and reason in `uncertainties`.
- Never fabricate software state, missing datasets, or unexecuted checks.

## Extra Verification
- Re-run `--mode check` or `verify` after any final edit to `/app/output/result.json`.

## Domain-Specific Contract Alignment
- Preserve exact input identifiers, units, and precision from `/input/case.json`.
- Log all intermediate diagnostics under `/app/work/` and deliver final structured results in `/app/output/result.json`.
