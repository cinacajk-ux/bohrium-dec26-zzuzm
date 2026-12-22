# Fidelity Lock Specification & Major Violation Prevention

## 1. Major Fidelity Violations (Cap R1 = 0, R <= 40)
- Inventing or altering numbers, subjects, methods, or citations.
- Turning planned/proposed/constructed examples into completed research.
- Inverting comparison direction or upgrading description into causation.
- Moving a citation onto a different claim.

## 2. Keep-As-Is Exception
If `E01` is already direct and clear, keeping it verbatim with an honest explanation in the fidelity table is explicitly accepted.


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
