# Material Indexing Specification (.docx, .csv, .md, .bib)

## 1. Multi-Format Extraction
- **`.docx` files**: Parse `word/document.xml` using `zipfile` + `xml.etree.ElementTree` to extract both body paragraphs (`w:p`) and table cells (`w:tbl`/`w:tr`/`w:tc`) without external binary dependencies.
- **`.csv` / `.tsv` files**: Extract headers, units, and numeric values.
- **`.bib` / `.md` / `.txt` files**: Extract DOIs (`10.\d{4,9}/...`), author-year keys, and numeric-unit pairs.

## 2. Grounded Fact Ledger
Every extracted number-unit pair (e.g., `148.2 m^2/g`, `p = 0.003`, `n = 48`) is stored with its source filename and line/paragraph index so the drafted manuscript can be audited deterministically.


## Extended Domain Reference & Edge-Case Matrix
| Edge Case | Detection Signal | Required Action | Verification |
| :--- | :--- | :--- | :--- |
| Partial or occluded input | Missing axis/table/paragraph | Record under `uncertainties` | Never fabricate |
| Conflicting metadata tag | Actual file differs from label | Trust actual file content | Log discrepancy |
| Numeric/unit mismatch | `mV` vs `V`, `n=` mismatch | Preserve exact source unit | Cross-check table |
| Out-of-scope span | Unnumbered or locked text | Keep byte-for-byte intact | Diff audit |
| Missing visual/material | Referenced without file | Add to `missing_visual_gaps` / `[GAP]` | Mark `无法确定` |

## Minimal End-to-End Invocation Walkthrough
1. Place input materials in `/input` (`case.json` or `input.json` plus attachments).
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json` to inventory all files.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/analysis.json` to execute domain extraction.
4. Inspect `/app/work/analysis.json` and draft the final deliverable without modifying locked spans or inventing missing data.
5. Write `/app/output/result.json` and run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.


## Extended Domain Reference & Edge-Case Matrix
| Edge Case | Detection Signal | Required Action | Verification |
| :--- | :--- | :--- | :--- |
| Partial or occluded input | Missing axis/table/paragraph | Record under `uncertainties` | Never fabricate |
| Conflicting metadata tag | Actual file differs from label | Trust actual file content | Log discrepancy |
| Numeric/unit mismatch | `mV` vs `V`, `n=` mismatch | Preserve exact source unit | Cross-check table |
| Out-of-scope span | Unnumbered or locked text | Keep byte-for-byte intact | Diff audit |
| Missing visual/material | Referenced without file | Add to `missing_visual_gaps` / `[GAP]` | Mark `无法确定` |

## Minimal End-to-End Invocation Walkthrough
1. Place input materials in `/input` (`case.json` or `input.json` plus attachments).
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json` to inventory all files.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/analysis.json` to execute domain extraction.
4. Inspect `/app/work/analysis.json` and draft the final deliverable without modifying locked spans or inventing missing data.
5. Write `/app/output/result.json` and run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.
