# Axis Calibration, Scale Bars, and Unit Traps

## 1. Axis Type Verification
Before reading any coordinate value, inspect the tick spacing on both x and y axes:
- **Linear axis**: Equal pixel spacing between equal numeric increments (e.g., 0, 200, 400, 600 mV).
- **Log10 axis**: Equal pixel spacing between powers of 10 (e.g., 10^-2, 10^-1, 10^0, 10^1), often accompanied by unevenly spaced minor ticks (2, 3, ..., 9) compressing toward the upper decade. Never interpolate linearly between decade ticks.
- **Dual-Y axis**: Left and right vertical axes carry different physical quantities and units (e.g., left: Specific Capacity in `mAh g^-1`; right: Coulombic Efficiency in `%`). Always bind each curve to its axis via arrow indicators, color coding, or legend markers.

## 2. Unit & Magnitude Traps
- Electrochemistry: `mV` vs `V` (1000x), `mA cm^-2` vs `A cm^-2`, `RHE` vs `Ag/AgCl` vs `SCE` reference potentials.
- Spectroscopy: `cm^-1` (wavenumber) vs `nm` (wavelength) vs `eV` (binding/photon energy).
- Microscopy: `nm` vs `μm` vs `mm` on scale bars; never convert without reading the exact scale bar text.

## 3. Error Bars & Significance Markers
- Distinguish `± SD` (standard deviation), `± SE` (standard error), and `95% CI` from the figure caption or table footnote.
- Record significance stars (`* p < 0.05`, `** p < 0.01`, `*** p < 0.001`, `ns`) with the exact pair of groups bracketed.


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
