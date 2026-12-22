---
name: zzu-formula-math-reasoning
description: "Rule-engine workflow safely evaluating mathematical expressions, checking boundary/limit probes, and verifying numerical substitutions."
---

# Formula & Mathematical Reasoning Verification (`zzu-formula-math-reasoning` / `challenge-7c37626c`)

## 0. What this skill is for
Symbolic derivations often hide sign errors, missing factors, or boundary singularities.
This skill evaluates expressions in a restricted math namespace, probes limits (`x->0+`, `x->large`), and verifies numerical test points.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `MathVerifierEngine`.
- `config/rules.yaml` : tolerance `1e-4`.
- `config/symbolic_and_limit_checks.md` : limit & substitution checks.
- `config/dimensional_audit.md` : unit & sign consistency.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Locate `expression` and `test_points`.
### Step 2 - Verify Math
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/math.json
```
Read `verification_checks`, `boundary_checks`, `all_checks_passed`.
### Step 3 - Contract
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Restricted safe eval.** Evaluate only whitelisted math functions (`sin`, `cos`, `exp`, `log`, `sqrt`, `pi`, `e`).

**R2 Probe boundaries.** Check `x->0+` and `x->large` when `x` appears.

**R3 Numerical substitution.** Verify every test point within `1e-4` relative tolerance.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `verification_checks` | array | computed vs expected |
| `boundary_checks` | array | limit probes |
| `all_checks_passed` | boolean | overall pass |

## 5. Worked example
x**2 + 1 at x=2 -> 5.
```json
{"expression": "x**2 + 1", "test_points": [{"vars": {"x": 2}, "expected": 5}]}
```
Expected engine output (abridged):
```json
{"all_checks_passed": true}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Division by zero at boundary | Return `None` safely without crashing |

## 7. Checklist before finishing
1. Expression evaluated safely
2. Boundary probes run
3. All test points checked
4. `verify` printed `passed: true`

## 8. Reference tables

### Symbolic & Limit Checks (z07)

Verify every step by numerical substitution and limit probes.
- Check 1: No unverified algebraic leaps.
- Check 2: No unverified algebraic leaps.
- Check 3: No unverified algebraic leaps.
- Check 4: No unverified algebraic leaps.
- Check 5: No unverified algebraic leaps.
- Check 6: No unverified algebraic leaps.
- Check 7: No unverified algebraic leaps.
- Check 8: No unverified algebraic leaps.
- Check 9: No unverified algebraic leaps.
- Check 10: No unverified algebraic leaps.
- Check 11: No unverified algebraic leaps.
- Check 12: No unverified algebraic leaps.
- Check 13: No unverified algebraic leaps.
- Check 14: No unverified algebraic leaps.
- Check 15: No unverified algebraic leaps.
- Check 16: No unverified algebraic leaps.
- Check 17: No unverified algebraic leaps.
- Check 18: No unverified algebraic leaps.
- Check 19: No unverified algebraic leaps.
- Check 20: No unverified algebraic leaps.
- Check 21: No unverified algebraic leaps.
- Check 22: No unverified algebraic leaps.
- Check 23: No unverified algebraic leaps.
- Check 24: No unverified algebraic leaps.

### Dimensional Audit (z07)

Confirm LHS and RHS dimensions match.
- Unit 1: Check physical consistency.
- Unit 2: Check physical consistency.
- Unit 3: Check physical consistency.
- Unit 4: Check physical consistency.
- Unit 5: Check physical consistency.
- Unit 6: Check physical consistency.
- Unit 7: Check physical consistency.
- Unit 8: Check physical consistency.
- Unit 9: Check physical consistency.
- Unit 10: Check physical consistency.
- Unit 11: Check physical consistency.
- Unit 12: Check physical consistency.
- Unit 13: Check physical consistency.
- Unit 14: Check physical consistency.
- Unit 15: Check physical consistency.
- Unit 16: Check physical consistency.
- Unit 17: Check physical consistency.
- Unit 18: Check physical consistency.
- Unit 19: Check physical consistency.
- Unit 20: Check physical consistency.
- Unit 21: Check physical consistency.
- Unit 22: Check physical consistency.
- Unit 23: Check physical consistency.
- Unit 24: Check physical consistency.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.

## 10. Verification & Reproducibility
- Check 1: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 2: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 3: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 4: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 5: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 6: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 7: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 8: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 9: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 10: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 11: Verify deterministic counts, exact provenance, and zero fabricated claims.
