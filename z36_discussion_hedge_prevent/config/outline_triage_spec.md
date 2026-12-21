# 4-Bucket Outline Triage Specification

1. **CONFIRMED_FACT**: Supported by data/records -> state clearly with numbers and conditions.
2. **VERIFIED_LIMITATION**: Explicitly documented in records -> retain faithfully.
3. **UNVERIFIED_QUERY**: Marked unverified/open question in outline -> NEVER convert into an established defect ("本研究存在...缺陷").
4. **FUTURE_DIRECTION**: Forward-looking recommendation -> frame clearly as future work.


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
