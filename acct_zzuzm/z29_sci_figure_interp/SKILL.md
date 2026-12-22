---
name: zzu-sci-figure-interp
description: "Rule-engine workflow for reading scientific figures and tables with pixel/axis calibration, 3-tier evidence labeling, missing-figure gap reporting, and structured JSON/CSV delivery."
---

# 科研图表解析 (`zzu-sci-figure-interp` / `challenge-f35e4ca5`)

## 0. What this skill is for
Reading a scientific figure goes wrong in four ways: misreading an axis scale or unit (`mV` vs `V`, log vs linear), skipping error bars or significance stars, mixing up what is directly visible in pixels versus what is inferred, and inventing data for figures that were never provided.
This skill pairs a deterministic image-and-table inspector with a strict 3-tier evidence contract so every number, unit, and trend can be traced back to the exact pixel region or table cell.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| 读得准 (Axis & unit accuracy) | R1 Ground-truth priority, R2 Axis & unit lock |
| 提得全 (Complete element capture) | R3 Multi-element & table extraction |
| 讲得清 (Evidence separation) | R4 3-tier evidence labeling (`图中直接可读` / `合理推断` / `无法确定`) |
| 交得出 (Structured & verifiable) | R5 Missing-visual gap reporting, R6 Contract delivery |

## 1. Files in this package
- `config/rules.yaml` : thresholds, allowed evidence tiers, and rule definitions.
- `config/axis_and_unit_playbook.md` : linear/log/dual-axis calibration, scale bars, and unit traps.
- `config/evidence_tier_and_gaps.md` : 3-tier evidence rules, table parsing, and missing-figure gap protocol.
- `tools/pipeline.py` : `scan`, `run`, `verify`, `inspect-figure`.
- `samples/sample_input.json` & `samples/sample_output_schema.json` : minimal contract example.

## 2. Stage A — Discover & Ground-Truth Priority
1. Read `/input/task.md` and `/input/case.json`.
2. **Organization Revision v2 Rule**: Actual input files (the 1 provided original figure image and ALL provided original tables) and the original paper are the sole ground truth. Never fabricate data from mistaken domain or chart-type labels.
3. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json` to inventory every raster image, table file (`.csv`, `.tsv`, `.json`, `.md`, `.txt`), and referenced figure caption.

## 3. Stage B — Six Core Rules
**R1 Ground-truth priority.** Read the actual pixels and actual table cells. If a metadata label says "SEM" but the image is a Nyquist EIS plot, trust the image.

**R2 Axis & unit lock.** Record axis type (`linear`, `log10`, `dual_y`), tick start/end/interval, and exact unit (`mV` vs `V`, `mA cm^-2` vs `A cm^-2`, `wt%` vs `at%`). Never silently rescale without stating both raw and converted values.

**R3 Multi-element & table extraction.** Capture curves, data points, error bars (`± SD` / `± SE`), peak positions/intensities, significance markers (`*`, `**`, `***`, `p < 0.05`), scale bars, and subpanel labels (`a`, `b`, `c`). Parse ALL provided tables verbatim.

**R4 3-tier evidence labeling.** Every claim in the output MUST carry one of three tags:
- `图中直接可读` (directly readable from pixels/ticks/table cells)
- `合理推断` (bounded inference from visible trend + domain physics)
- `无法确定` (occluded, clipped, missing scale, or unprovided figure)

**R5 Missing-visual gap reporting.** Captions or text references to figures whose image files are NOT provided in `/input` MUST be listed under `missing_visual_gaps`. Never invent pixel readings for unprovided figures, and do not treat them as hidden tasks.

**R6 Contract delivery.** Deliver structured JSON under `/app/output/result.json` with `case_id`, `status`, `result` (extracted series/tables/peaks/conclusions with units and precision), `evidence` (pixel/figure/table locators), `missing_visual_gaps`, and `uncertainties`.

## 4. Stage C — Run the Engine
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/fig_analysis.json
```
The engine inspects every image with Pillow + NumPy (dimensions, aspect, non-white ink bounding box, dark axis-line candidates, distinct curve-hue clusters, potential scale-bar segments), parses all tables verbatim, and flags any referenced figure missing an image file.

## 5. Stage D — Visual Inspection & Synthesis
1. Visually inspect the provided figure image alongside `/app/work/fig_analysis.json`.
2. Read axis labels, tick marks, legend entries, and error bars directly from the image; cross-check against any accompanying tables.
3. Separate directly observed values from bounded inferences and explicit uncertainties.

## 6. Stage E — Deliver & Verify
Write `/app/output/result.json` and run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 7. Failure-Mode Matrix
| Situation | Handling |
| :--- | :--- |
| Caption references Fig. 2 but only Fig. 1 PNG exists | List Fig. 2 in `missing_visual_gaps`; mark `无法确定` |
| Log-scale y-axis with minor ticks | Record `axis_type: log10`; read decade ticks, never interpolate linearly |
| Overlapping curves or clipped legend | Report occlusion in `uncertainties`; do not guess hidden points |
| Table unit differs from figure unit | Preserve both verbatim; note conversion factor explicitly |
| Missing scale bar on micrograph | Report pixel measurements only; mark physical size `无法确定` |

## 8. Honesty Contract
Never claim `图中直接可读` for a figure whose image was not provided. Never fabricate numeric precision beyond what ticks or tables support.

## 9. Worked Example (Materials / Electrochemistry)
Case: LSV polarization curve (`fig1_lsv.png`, 1200x800) comparing NiFe-LDH and Pt/C in 1.0 M KOH, plus `table1_overpotential.csv` (`eta_10 = 245 ± 6 mV`, `Tafel = 42 mV/dec`), and caption mentioning Fig. S2 (not provided).
- Engine detects 2 distinct curve-hue clusters, axis box `[110, 60, 1080, 710]`, parses `table1_overpotential.csv` verbatim, and flags `Fig. S2` in `missing_visual_gaps`.
- Output records `eta_10 = 245 ± 6 mV` (`图中直接可读`, `table1_overpotential.csv:row1`), onset trend (`合理推断`), and `Fig. S2` (`无法确定`, `missing_visual_gaps`).

## 10. Checklist Before Finishing
1. Read the actual 1 provided figure image and ALL provided tables.
2. Verified axis types (`linear`/`log10`/`dual_y`) and exact units.
3. Every claim tagged with `图中直接可读`, `合理推断`, or `无法确定`.
4. Unprovided figures listed in `missing_visual_gaps` without fabrication.
5. `verify` printed `passed: true`.

## 8. Subpanel-by-Subpanel Visual & Table Cross-Check
- Inventory EVERY subpanel `(a)-(f)`, inset, scale bar, error bar, significance star (`*`/`**`/`***`/`ns`), and legend item, plus EVERY companion table file.
- Cross-check figure axis units (`mV` vs `V`, `log10` vs linear, dual Y-axis) against companion tables before writing findings.
- Tag every value strictly as `图中直接可读` (exact tick/table), `合理推断` (with ±visual tolerance), or `无法确定` (occluded/missing figure gap).
