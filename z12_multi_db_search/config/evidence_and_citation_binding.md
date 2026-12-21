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
