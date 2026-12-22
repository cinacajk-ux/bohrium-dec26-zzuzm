# Environment Lock & Metric Tolerance Specification

## 1. Environment Controls
- Record Python/CUDA/runtime version, pinned dependency manifest, and `random_seed`.
- Missing any control is logged in `env_audit.missing_controls` and surfaced in `uncertainties`.

## 2. Metric Tolerance
- Compute `abs_diff = |reproduced - reported|` and `rel_diff_pct = 100 * abs_diff / max(|reported|, 1e-12)`.
- Default relative tolerance is `2.0%` unless overridden by the paper's stated variance.
