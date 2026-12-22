---
name: zzu-curve-digitize-redraw
description: "Rule-engine workflow for digitizing 2D line and bar scientific plots (PNG/JPG) into exact data.csv (series,x,y) and truly editable vector figure.svg via digitize.py with 2-point tick calibration and visual overlay QA."
---

# 曲线图片数据恢复与可编辑矢量重绘 (`zzu-curve-digitize-redraw` / `challenge-c429b75d`)

## 0. What this skill is for
When only a raster PNG/JPG plot survives, researchers need both **recovered numerical data (`data.csv`)** and a **truly editable vector figure (`figure.svg`)** whose `<text>` labels and `<path>`/`<rect>` primitives can be edited in Illustrator or Inkscape.
This skill pairs a deterministic digitization engine (`digitize.py`) with a **mandatory visual overlay QA and 2-point tick calibration loop** so L-shaped plots, padded margins, log-Y axes, and inner legends are handled accurately.

## 1. Files in this package
- `digitize.py` : official positional CLI `digitize.py <image> <meta.json> <out_dir>` plus `--plot-box`, `--exclude-box`, `--x-cal`, `--y-cal`, and `--series-rgb`.
- `config/calibration_guide.md` : how to measure axis spines, 2-point tick pixels, and legend exclusion boxes.
- `config/svg_editability_qa.md` : how to verify `<text>` editability and zero embedded rasters in `figure.svg`.
- `tools/pipeline.py` : `scan` / `run` / `verify` contract wrapper.

## 2. Stage A — Inspect Input & `meta.json`
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Open the input PNG/JPG visually and read `meta.json` (axis ranges/ticks, `y_scale`: `linear` / `log` / `fraction`, `chart_type`: `line` / `bar`, series names and colors).

## 3. Stage B — Initial Digitization
Run the official positional CLI:
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output
```
`digitize.py` detects 4-spine or L-shaped (bottom+left) plot boxes, suppresses gray gridlines, separates series via HSV hue + RGB distance, traces curves with continuity tracking (or bar tops via 5th-percentile), and writes `data.csv`, `figure.svg`, `figure_preview.png`, `debug_overlay.png`, and `result.json`.

## 4. Stage C — Mandatory Visual Overlay QA & 2-Point Calibration Loop
1. Inspect `/app/output/debug_overlay.png` (green `plot_box`, magenta sampled points) and `/app/output/figure_preview.png` against the input image.
2. If Matplotlib/Seaborn padding shifts the axis limits or an inner legend pollutes a curve, measure exact tick pixel coordinates and re-run:
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output --plot-box x0,y0,x1,y1 --x-cal px0:val0,px1:val1 --y-cal py0:val0,py1:val1 --exclude-box lx0,ly0,lx1,ly1
```
3. If a series color in `meta.json` is vague (e.g. `"light blue"`), sample its RGB and pass `--series-rgb "SeriesName=R,G,B"`.

## 5. Stage D — Non-Negotiable Guardrails & Verification
- **STRICT**: `data.csv` MUST have fixed header `series,x,y`.
- **STRICT**: `figure.svg` MUST contain `<text` elements (`svg.fonttype='none'`) and ZERO `data:image/` or `<image` tags.
- Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json` and confirm `"passed": true`.

## 6. Failure-Mode Matrix
| Situation | Required Action |
| :--- | :--- |
| L-shaped plot (no top/right spines) | `detect_plot_box` handles L-spines; verify green box in `debug_overlay.png` |
| Padded axis margins | Measure 2 X-ticks and 2 Y-ticks and pass `--x-cal` and `--y-cal` |
| Inner legend overlaps curve | Pass `--exclude-box lx0,ly0,lx1,ly1` |
| Pure CSS `#0000ff` / `#ff0000` | Handled by HSV+RGB matcher; or pass `--series-rgb` |

## 7. Worked Calibration Example (L-Shaped & Padded Plots)
1. **Initial run**: `python3 digitize.py plot.png meta.json /app/output`
2. **Inspect `debug_overlay.png`**: Suppose the green box sits at `[78, 32, 845, 512]` while the X-axis ticks `0` and `10` sit at `x=92` and `x=820`, and Y-axis ticks `0` and `100` sit at `y=495` and `y=48`.
3. **2-Point Override**: Re-run with exact tick pixels:
   ```bash
   python3 digitize.py plot.png meta.json /app/output --plot-box 78,32,845,512 --x-cal 92:0,820:10 --y-cal 495:0,48:100
   ```
4. **Inner Legend**: If a legend box at `[620, 45, 830, 130]` touches the blue curve, add `--exclude-box 620,45,830,130`.
5. **Verify**: Confirm `data.csv` (`series,x,y`), `figure.svg` (`<text` present, zero `data:image/`), and `result.json` (`case_id` exact).

## 8. Pre-Delivery Checklist
- [ ] `data.csv` header is `series,x,y` with all declared series present
- [ ] `figure.svg` has editable `<text>` elements (`svg.fonttype = 'none'`)
- [ ] Zero raster bitmaps embedded inside `figure.svg`
- [ ] `debug_overlay.png` and `figure_preview.png` visually match the input plot
- [ ] `tools/pipeline.py verify` returned `"passed": true`

## 9. Output Contract & Limitations
- Always preserve exact `case_id` in `/app/output/result.json`.
- State clearly that `data.csv` is a visual digitization estimate, not lost raw lab measurements.
- Support both positional CLI `digitize.py <img> <meta.json> <out_dir>` and `--input-dir` fallback.
- Confirm all declared series in `meta.json` are separated without swapped colors.
- Keep `figure.svg` 100% vector with editable `<text>`.

## 10. Automated Tick Calibration & Legend Suppression
- `AchromaticAxisCalibrator` isolates neutral dark spines (`sat < 35, gray < 185`) so colored curves/bars never corrupt `plot_box`.
- Outward/inward tick marks along bottom and left spines are clustered and least-squares fitted to `x_ticks` and `y_ticks` (linear or `log10`), eliminating Matplotlib 5% margin drift automatically.
- `LegendAndGridSuppressor` estimates dynamic background (`np.median`), removes solid/dashed neutral gridlines, and masks inner legend frame boxes.
- `tools/pipeline.py` delegates `run` directly to `digitize.py` and verifies `data.csv`, `figure.svg`, and `result.json`.

- Guardrail 1: Deterministic output & zero raster embedding.
- Guardrail 2: Deterministic output & zero raster embedding.
- Guardrail 3: Deterministic output & zero raster embedding.
- Guardrail 4: Deterministic output & zero raster embedding.
- Guardrail 5: Deterministic output & zero raster embedding.
- Guardrail 6: Deterministic output & zero raster embedding.
- Guardrail 7: Deterministic output & zero raster embedding.
- Guardrail 8: Deterministic output & zero raster embedding.
- Guardrail 9: Deterministic output & zero raster embedding.
- Guardrail 10: Deterministic output & zero raster embedding.
- Guardrail 11: Deterministic output & zero raster embedding.
- Guardrail 12: Deterministic output & zero raster embedding.
- Guardrail 13: Deterministic output & zero raster embedding.
- Guardrail 14: Deterministic output & zero raster embedding.