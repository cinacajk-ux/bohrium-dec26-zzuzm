# Reference & Contract Alignment
- Preserve exact source identifiers, DOIs, and provenance tags from `/input`.
- Store intermediate diagnostics under `/app/work/` and deliver `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Finite snapshot only: never claim live remote database coverage, global recall, or fabricated human review.
- Always run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` before finishing.
## Common Reviewer Pitfalls & Fixes
- **Dropping provenance**: Deduplicating without keeping all source database tags loses traceability. Always store a list of `source_provenance`.
- **Single-paper summary**: Multi-document comparison requires a common-field matrix and 6-axis comparability check across all supplied documents.
- **Equating not_reported with low risk**: Missing methodological details must be tagged `not_reported`, never `low`.
- **Unreconciled PRISMA counts**: Always verify `identified - duplicates == screened` and `full_text_assessed == included + sum(exclusion_reasons)`.
