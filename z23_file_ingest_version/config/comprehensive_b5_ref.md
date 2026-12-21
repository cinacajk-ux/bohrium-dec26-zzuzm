# Comprehensive Domain Reference & Reviewer FAQ

## 1. Key Quality Principles
- **Version & Dedup**: Use SHA-256 for exact file duplicates and normalized keys for alias duplicates.
- **Knowledge Graph**: Keep Paper 1 and Paper 2 metadata strictly isolated; execute >= 3 concrete graph queries.
- **Scientific Audit**: Report typed findings (`logic_jump`, `method_stat`, `pii`, `orphan_citation`) with exact locators, and allow `0` findings on clean drafts.
- **Series Style**: Verify aspect ratio and background luminance consistency across all PNGs in the series.

## 2. Pre-Submission Checklist
1. `/input` untouched; intermediate logs in `/app/work/`.
2. `/app/output/result.json` contains `case_id`, `status`, `result`, `evidence`, `uncertainties`.
3. Verification CLI exits `0` with `passed: true`.


## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying files without modifying `/input`.
2. Run `tools/pipeline.py run` (or `engine/verifier.py --mode analyze`) and inspect `/app/work/`.
3. Preserve every `doc_id`, `sha256`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Anti-Fabrication & Zero-Forced-Defect Guardrails
- Never invent answers when evidence is absent (`insufficient_evidence`).
- Never force defect verdicts on consistent manuscripts.
- Never overwrite raw input files.
