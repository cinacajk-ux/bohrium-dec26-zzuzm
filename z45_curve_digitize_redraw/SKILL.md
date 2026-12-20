---
name: zzu-curve-digitize-redraw
description: "Digitize 2D line/bar scientific plot images (PNG/JPG) via digitize.py with visual axis/tick calibration, HSV+RGB series separation, data.csv (series,x,y), and editable <text> figure.svg."
---

# 曲线图片数据恢复与可编辑矢量重绘 (`zzu-curve-digitize-redraw` / `challenge-c429b75d`)

## Role & Scope
Recover visually distinguishable 2D line/bar data from raster PNG/JPG plots into `data.csv` (`series,x,y`) and truly editable vector `figure.svg` (`<text>` + vector primitives, zero embedded raster).

## Stage 1: Input & Meta Inspection
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect the input PNG/JPG visually and read `meta.json` (x/y ticks, scale `linear`/`log`/`fraction`, axis labels, series names/colors/chart_type).

## Stage 2: Initial Digitization & Visual Calibration Loop
1. Run the official positional CLI:
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output
```
2. **Mandatory Visual QA**: Inspect `/app/output/debug_overlay.png` (green detected `plot_box` + magenta sampled points) and `/app/output/figure_preview.png` against the input image!
3. If the auto-detected axis box or an inner legend causes >2 px misalignment, measure exact axis spine pixels `(x0,y0,x1,y1)` and legend box, then re-run:
```bash
python3 digitize.py <image_path> <meta_json_path> /app/output --plot-box x0,y0,x1,y1 --exclude-box lx0,ly0,lx1,ly1
```

## Stage 3: Contract & Editability Gate
- Confirm `/app/output/data.csv` has fixed header `series,x,y` and all declared series.
- Confirm `/app/output/figure.svg` contains `<text` elements and ZERO `data:image/` or `<image` tags.
- Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json`.

## Stage 4: Edge Cases & Non-Fabrication Guardrails
- Support linear X-axis and linear/log/fraction Y-axis; preserve exact series names and colors from meta.json.
- Never embed the source PNG/JPG inside figure.svg; never fabricate lost raw measurements.
- Disclose occluded/overlapping curve regions honestly in result.json limitations.
