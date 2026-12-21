# Comprehensive Domain Reference, Edge Cases & Reviewer FAQ

## 1. Finite-Snapshot & Anti-Fabrication Policy
Every task in this series operates over a **finite snapshot** of supplied documents, records, or queries under `/input`.
- Never claim live remote database coverage, global recall across unprovided corpora, or fabricated human peer-review signoffs.
- When a field, legal status, randomization detail, or comparator axis is absent from `/input`, record it explicitly as `not_reported`, `unknown`, or an entry in `uncertainties`.

## 2. Provenance & Traceability Requirements
- **Multi-database & tracking**: Retain all `source_provenance` tags when merging duplicate DOIs or titles.
- **Multi-document comparison**: Bind every cell in the comparison matrix to `(source_document_id, paragraph_id)` and run the 6-axis comparability check (`task`, `metric`, `units`, `material`, `pollutant`, `budget`) before quantitative synthesis.
- **Systematic review & deep research**: Reconcile PRISMA counts (`identified - duplicates == screened`) and link every sub-question to explicit `supporting_sources` or `evidence_gaps`.

## 3. Pre-Submission Verification Checklist
1. `/input` files remain completely untouched.
2. All intermediate diagnostics are stored under `/app/work/`.
3. `/app/output/result.json` contains `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
4. Verification CLI (`verify` or `--mode check`) exits `0` with `passed: true`.
