# Reference & Contract Alignment
- Preserve exact source identifiers, DOIs, and provenance tags from `/input`.
- Store intermediate diagnostics under `/app/work/` and deliver `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Finite snapshot only: never claim live remote database coverage, global recall, or fabricated human review.
- Always run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` before finishing.
## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying corpus files without modifying `/input`.
2. Run the deterministic Python pre-analysis (`run` / `--mode analyze`) and inspect `/app/work/` diagnostics.
3. Preserve every `source_provenance`, `source_document_id`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Finite-Snapshot & Anti-Fabrication Guardrails
- Never extrapolate global recall, live database coverage, or unmeasured clinical/legal conclusions.
- Flag any missing field, unknown legal status, non-comparable axis, or empty evidence cell explicitly.
