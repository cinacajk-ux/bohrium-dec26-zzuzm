---
name: zzu-formula-math-reasoning
description: "Rule-engine workflow for symbolic formula derivation, SI dimensional-vector algebra, asymptotic limit probes, and numerical spot-checking."
---

# Formula & Mathematical Reasoning (`zzu-formula-math-reasoning` / `challenge-7c37626c`)

## 0. Engineering Objective
Symbolic derivations fail silently when a factor of $2\pi$, a sign flip, or an incompatible unit slips into an intermediate step. This skill enforces deterministic verification at every transformation: SI base-dimension vector algebra `[M, L, T, I, Theta, N, J]`, Buckingham Pi dimensionless group checks, asymptotic limit probes (`x -> 0`, `x -> inf`, `epsilon -> 0`), and randomized numerical substitution against a reference expression.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Dimensional Homogeneity (35%) | 7-element SI exponent vector equality across `+`, `-`, `=` |
| Boundary & Limit Consistency (30%) | Automated `x -> 0`, `x -> inf`, and degenerate-case probes |
| Algebraic & Numerical Equivalence (25%) | Multi-point floating-point evaluation & sign/factor audit |
| Provenance & Delivery (10%) | Step-by-step derivation trace + `/app/output/result.json` |

## 1. Package Layout
- `config/dimensional_audit.md` : SI base-unit vector rules and transcendental argument constraints.
- `config/symbolic_and_limit_checks.md` : asymptotic boundary probes and numerical spot-check protocol.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Parse & Register Symbols
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Extract every symbol, physical constant, unit, and domain constraint (`x > 0`, `|r| < 1`, `N >= 1`) from `/input/case.json`.
3. Map each quantity to its 7-tuple SI dimension vector:
   - Force $F$: `[1, 1, -2, 0, 0, 0, 0]` (`kg*m/s^2`)
   - Energy $E$: `[1, 2, -2, 0, 0, 0, 0]` (`kg*m^2/s^2`)
   - Pressure $P$: `[1, -1, -2, 0, 0, 0, 0]` (`kg/(m*s^2)`)
   - Angular frequency $\omega$: `[0, 0, -1, 0, 0, 0, 0]` (`s^-1`)

## 3. Stage B — Dimensional & Algebraic Verification
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/audit.json` and enforce:
1. **Additive homogeneity**: In `A + B = C`, `dim(A) == dim(B) == dim(C)`.
2. **Transcendental purity**: Arguments to `exp()`, `log()`, `sin()`, `cos()`, `erf()` must be strictly dimensionless `[0,0,0,0,0,0,0]`.
3. **Asymptotic limits**: Evaluate the derived closed form at `x -> 0+`, `x -> inf`, and critical singularities; verify physical/mathematical behavior matches the problem statement.
4. **Numerical spot-check**: Evaluate both the starting integral/equation and final closed form at 5+ distinct interior points; require relative error `< 1e-9`.

## 4. Worked Derivation Audit Example
Suppose a candidate derives $T = 2\pi \sqrt{g / L}$ for a simple pendulum period:
- `dim(g / L) = [0,1,-2,...] / [0,1,0,...] = [0,0,-2,...]`, so `dim(sqrt(g/L)) = [0,0,-1,...]` (`s^-1`, frequency, NOT period `s`).
- **Action**: Flag `DIMENSIONAL_INVERSION` immediately and correct to $T = 2\pi \sqrt{L / g}$.

## 5. Stage C — Final Contract Verification
Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.
Confirm `status` is `"ok"` (or `"partial"` with explicit `uncertainties`), zero ungrounded constants, and all derivation steps traceable to `/input`.
## 6. Output Contract & Schema
Every run must emit `/app/output/result.json` conforming to:
- `case_id` (`string`): exact match to `/input/case.json` `case_id`.
- `status` (`string`): `"ok"`, `"partial"`, or `"error"`.
- `result` (`object`): primary structured deliverable for this challenge.
- `evidence` (`array`): verifiable pointers (`file`, `line` / `section`, `sha256` or `id`) grounded in `/input`.
- `uncertainties` (`array`): explicit missing inputs, unverified assumptions, or boundary caveats.

## 7. Edge-Case Recovery & Provenance Protocol
| Failure Mode | Detection Signal | Required Recovery |
| :--- | :--- | :--- |
| Missing `/input` field | `scan` reports absent key or empty list | Set `status: "partial"`, log exact missing key in `uncertainties` |
| Conflicting source values | Two input records disagree on metric/date | Preserve both values with source pointers; never average silently |
| Out-of-scope citation | Reference ID not found in `scan.json` | Strip ungrounded citation and re-run `verify` |

## 8. Pre-Delivery Gate
1. Confirm `/app/work/` contains intermediate audit logs (`scan.json` and run output).
2. Confirm `/app/output/result.json` passes `tools/pipeline.py verify` with exit code `0`.
3. Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
## 9. Deterministic Audit Checklist
- [ ] All `/input` artifacts hashed and indexed in `/app/work/scan.json`
- [ ] Domain-specific invariants checked and logged in `/app/work/`
- [ ] Every numeric value and identifier traceable to `/input`
- [ ] `tools/pipeline.py verify` exited with status `0`
## 10. Traceability, Provenance & Reproducibility Standards
- Every numerical claim, metric, identifier, or classification label in `/app/output/result.json` must map back to a concrete file path, record ID, or SHA-256 digest recorded in `/app/work/scan.json`.
- Intermediate artifacts (`scan.json`, domain analysis JSON, and `verify.json`) must remain in `/app/work/` so an independent reviewer can audit every step without re-running from scratch.
- When `/input` omits required baselines, splits, or metadata, never interpolate or extrapolate from memory: set `status: "partial"` and document the exact gap in `uncertainties`.
- Before final delivery, confirm that no temporary files, binary caches, or unverified assertions leak into `/app/output/result.json`.

### Quick Troubleshooting Matrix
| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `verify` exits `1` | `case_id` mismatch or invalid `status` | Align `case_id` with `/input/case.json` and use `ok/partial/error` |
| Empty `evidence` array | Identifiers not linked to `scan.json` | Populate `file` and `id`/`section` pointers for every claim |
| Unexplained `partial` | Missing `uncertainties` explanation | Add explicit missing-field or boundary note to `uncertainties` |
