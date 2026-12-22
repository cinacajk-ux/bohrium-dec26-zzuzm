# Evidence & Citation Binding Reference

## 1. Source Locator Format
Every extracted claim, Risk-of-Bias rating, or comparison cell should carry an explicit locator:
- `source_document_id`: exact document or paper identifier from `/input`
- `paragraph_id` or `section`: exact paragraph or section heading
- `doi` or `patent_number`: canonical identifier when available

## 2. Handling Missing or Conflicting Evidence
- If a document omits a required field (e.g., randomization method, legal status, or unit), record `"not_reported"` or `"unknown"` and add an entry to `uncertainties`.
- If two documents disagree on units, metrics, or experimental conditions, preserve both values with their respective `source_document_id`s and flag the mismatch rather than averaging or overwriting.
- Never fabricate citations, DOIs, or remote database results not present in `/input`.

## 3. Quality Gate Summary
- Zero fabricated DOIs, remote database counts, or unexecuted human reviews.
- All missing fields, unknown statuses, and non-comparable axes explicitly logged in `uncertainties`.

## 4. Reproducibility Standards
- All intermediate diagnostics saved under `/app/work/`, and final `/app/output/result.json` verified with `passed: true`.
- Package contains strictly UTF-8 text files (no binary artifacts, no `__pycache__`, no symlinks, no secrets).

## 5. Escalation Rules
- If `/input/case.json` is incomplete, emit `"status": "partial"` and list every missing item in `uncertainties`.
- Never overwrite raw input files or guess unprovided metadata.

## 6. Verification Command Reference
- Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` (for `zzu-zm`) or `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` (for `lzy`) to confirm `passed: true`.
- Never omit `case_id` or `status` in `/app/output/result.json`.
