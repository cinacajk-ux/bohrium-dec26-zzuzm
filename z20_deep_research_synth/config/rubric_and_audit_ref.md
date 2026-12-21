# Rubric & Audit Reference


## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying corpus files without modifying `/input`.
2. Run the deterministic Python pre-analysis (`run` / `--mode analyze`) and inspect `/app/work/` diagnostics.
3. Preserve every `source_provenance`, `source_document_id`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Finite-Snapshot & Anti-Fabrication Guardrails
- Never extrapolate global recall, live database coverage, or unmeasured clinical/legal conclusions.
- Flag any missing field, unknown legal status, non-comparable axis, or empty evidence cell explicitly.


## Common Reviewer Pitfalls & Fixes
- **Dropping provenance**: Deduplicating without keeping all source database tags loses traceability. Always store a list of `source_provenance`.
- **Single-paper summary**: Multi-document comparison requires a common-field matrix and 6-axis comparability check across all supplied documents.
- **Equating not_reported with low risk**: Missing methodological details must be tagged `not_reported`, never `low`.
- **Unreconciled PRISMA counts**: Always verify `identified - duplicates == screened` and `full_text_assessed == included + sum(exclusion_reasons)`.
