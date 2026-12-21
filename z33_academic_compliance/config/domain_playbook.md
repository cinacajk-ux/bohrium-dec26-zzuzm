# Reference & Contract Alignment
- Preserve exact source identifiers, DOIs, and provenance tags from `/input`.
- Store intermediate diagnostics under `/app/work/` and deliver `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Finite snapshot only: never claim live remote database coverage, global recall, or fabricated human review.
- Always run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` before finishing.
## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying files without modifying `/input`.
2. Run `tools/pipeline.py run` (or `engine/verifier.py --mode analyze`) and inspect `/app/work/`.
3. Preserve every `doc_id`, `sha256`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Anti-Fabrication & Zero-Forced-Defect Guardrails
- Never invent answers when evidence is absent (`insufficient_evidence`).
- Never force defect verdicts on consistent manuscripts.
- Never overwrite raw input files.
