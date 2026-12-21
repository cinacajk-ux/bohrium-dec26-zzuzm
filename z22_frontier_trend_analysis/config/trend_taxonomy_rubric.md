# Frontier Trend Classification Rubric (z22)

## 1. Quantitative Metrics
- **CAGR**: `(end_count / max(1, start_count)) ** (1 / max(1, years)) - 1`
- **3-Year Velocity**: share of publications/citations in the most recent 3 years.
- **Inflection Point**: year with maximum year-over-year acceleration.

## 2. Four-Class Taxonomy
- `Emerging`: low base, high recent CAGR (> 25%) and > 50% volume in last 3 years.
- `Accelerating`: substantial base with sustained positive CAGR (> 10%).
- `Mature`: high volume with flat CAGR (-5% to +10%).
- `Declining`: negative CAGR (< -5%) over the recent window.
