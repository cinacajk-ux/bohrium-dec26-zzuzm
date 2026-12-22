# Editable SVG & Data Contract QA (z45)

## 1. `data.csv` Contract
- Fixed header: `series,x,y`.
- Every declared series in `meta.json` must appear with numeric `x` and `y`.

## 2. `figure.svg` Editability Gate
- `plt.rcParams['svg.fonttype'] = 'none'` ensures text is emitted as real `<text>` elements.
- ZERO `data:image/` or `<image` tags are permitted — never embed the source PNG/JPG.
- Verify `x_ticks`, `y_ticks`, `y_scale` (`linear`/`log`/`fraction`), labels, colors, and legend match `meta.json`.

## Verification Commands
- Run `python3 digitize.py <img.png> <meta.json> /app/output` and inspect `debug_overlay.png`.
- Confirm `grep -c '<text' /app/output/figure.svg` > 0 and `grep -c 'data:image/' /app/output/figure.svg` == 0.
- For log-Y plots, verify `y_min > 0` and `y_max > y_min` before running.
- For bar charts, verify bar tops are sampled cleanly without legend interference.
- Check that `figure_preview.png` matches the original aspect ratio, axis range, and legend placement.
- Check that `data.csv` has no NaN, Inf, or duplicate header rows.
- Confirm `result.json` lists `data_csv` and `figure_svg` paths under `/app/output/`.
