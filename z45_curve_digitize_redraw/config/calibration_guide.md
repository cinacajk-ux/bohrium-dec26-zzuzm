# Axis & Tick Calibration Guide (z45)

## 1. Reading `debug_overlay.png`
- The green rectangle shows the detected `(x0, y0, x1, y1)` plot box.
- Magenta dots show the exact pixel coordinates sampled for `data.csv`.

## 2. When to use `--x-cal` and `--y-cal`
- Many scientific plots (Matplotlib, Seaborn, Origin) add 5% padding between the first/last tick and the axis spine.
- Measure two known X-tick pixels `px0:val0,px1:val1` and two Y-tick pixels `py0:val0,py1:val1` and pass them directly.

## 3. Legend & Gridline Suppression
- Gray gridlines are suppressed automatically, but colored legend lines inside the plot box should be masked with `--exclude-box lx0,ly0,lx1,ly1`.
- For vague color names, sample RGB from the curve and pass `--series-rgb "Name=R,G,B"`.

## Verification Commands
- Run `python3 digitize.py <img.png> <meta.json> /app/output` and inspect `debug_overlay.png`.
- Confirm `grep -c '<text' /app/output/figure.svg` > 0 and `grep -c 'data:image/' /app/output/figure.svg` == 0.
- For log-Y plots, verify `y_min > 0` and `y_max > y_min` before running.
- For bar charts, verify bar tops are sampled cleanly without legend interference.
