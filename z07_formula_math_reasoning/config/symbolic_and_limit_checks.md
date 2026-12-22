# Asymptotic Limit Probes & Numerical Spot-Checking

## 1. Mandatory Limit Probes
For every derived expression `f(x; params)`:
1. **Small-parameter limit** (`x -> 0+` or `epsilon -> 0`): Expand to leading order and confirm it recovers the linearized or unperturbed baseline.
2. **Large-parameter limit** (`x -> inf`): Confirm expected decay, saturation, or power-law scaling without spurious divergence.
3. **Symmetry / Conservation**: If the governing equation is invariant under `x <-> -x` or `a <-> b`, verify `f` preserves that symmetry.

## 2. Multi-Point Numerical Spot-Check
- Sample at least 5 interior points avoiding branch cuts and poles.
- Compare numerical quadrature / finite-difference / root-residual against the closed-form candidate.
- Require `|candidate - reference| / max(1.0, |reference|) < 1e-9`.
- Record all test points and residuals in `/app/work/audit.json` so reviewers can audit without re-running.
