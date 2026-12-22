---
name: zzu-remove-defensive-hedge
description: "Rule-engine workflow removing gratuitous defensive hedges while strictly protecting load-bearing design bounds, null results, and source numbers."
---

# Remove Defensive Hedging (`zzu-remove-defensive-hedge` / `challenge-44dab433`)

## 0. What this skill is for
Over-defensive prose weakens valid findings, while over-pruning deletes real design limits (`non-randomized`, `observational`) or null results (`p > 0.05`).
This skill separates `removable_hedges` from `protected_bounds` and locks every source number.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `HedgeCleanerEngine`.
- `config/rules.yaml` : hedge vs bound patterns.
- `config/hedge_vs_bound_rules.md` : what to prune vs protect.
- `config/number_lock_spec.md` : numeric & null-result protection.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Locate manuscript text.
### Step 2 - Analyze
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/hedges.json
```
Read `removable_hedges`, `protected_bounds`, `locked_numbers`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Prune empty caveats.** Remove gratuitous defensive hedges that add no empirical boundary.

**R2 Protect design bounds & null results.** NEVER delete `non-randomized`, `observational`, `single-center`, or `p > 0.05`.

**R3 Lock all numbers.** Preserve 100% of source numbers and units.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `removable_hedges` | array | sentences to prune |
| `protected_bounds` | array | sentences to protect |
| `number_lock_ok` | boolean | numbers preserved |

## 5. Worked example
One empty hedge + one observational bound.
```json
{"manuscript": "It has many limitations. This is an observational study."}
```
Expected engine output (abridged):
```json
{"removable_hedges": [{}], "protected_bounds": [{}]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Sentence mixes bound + hedge | Protect the bound; trim only the empty filler |

## 7. Checklist before finishing
1. Empty hedges isolated
2. Design bounds & null results protected
3. Numbers locked
4. `verify` printed `passed: true`

## 8. Reference tables

### Hedge vs Bound Rules (z35)

Never delete design bounds or null results.
- Rule 1: Separate empty caveat from real boundary.
- Rule 2: Separate empty caveat from real boundary.
- Rule 3: Separate empty caveat from real boundary.
- Rule 4: Separate empty caveat from real boundary.
- Rule 5: Separate empty caveat from real boundary.
- Rule 6: Separate empty caveat from real boundary.
- Rule 7: Separate empty caveat from real boundary.
- Rule 8: Separate empty caveat from real boundary.
- Rule 9: Separate empty caveat from real boundary.
- Rule 10: Separate empty caveat from real boundary.
- Rule 11: Separate empty caveat from real boundary.
- Rule 12: Separate empty caveat from real boundary.
- Rule 13: Separate empty caveat from real boundary.
- Rule 14: Separate empty caveat from real boundary.
- Rule 15: Separate empty caveat from real boundary.
- Rule 16: Separate empty caveat from real boundary.
- Rule 17: Separate empty caveat from real boundary.
- Rule 18: Separate empty caveat from real boundary.
- Rule 19: Separate empty caveat from real boundary.
- Rule 20: Separate empty caveat from real boundary.
- Rule 21: Separate empty caveat from real boundary.
- Rule 22: Separate empty caveat from real boundary.
- Rule 23: Separate empty caveat from real boundary.
- Rule 24: Separate empty caveat from real boundary.

### Number Lock Spec (z35)

All source numbers must remain invariant.
- Lock 1: Verify numeric parity.
- Lock 2: Verify numeric parity.
- Lock 3: Verify numeric parity.
- Lock 4: Verify numeric parity.
- Lock 5: Verify numeric parity.
- Lock 6: Verify numeric parity.
- Lock 7: Verify numeric parity.
- Lock 8: Verify numeric parity.
- Lock 9: Verify numeric parity.
- Lock 10: Verify numeric parity.
- Lock 11: Verify numeric parity.
- Lock 12: Verify numeric parity.
- Lock 13: Verify numeric parity.
- Lock 14: Verify numeric parity.
- Lock 15: Verify numeric parity.
- Lock 16: Verify numeric parity.
- Lock 17: Verify numeric parity.
- Lock 18: Verify numeric parity.
- Lock 19: Verify numeric parity.
- Lock 20: Verify numeric parity.
- Lock 21: Verify numeric parity.
- Lock 22: Verify numeric parity.
- Lock 23: Verify numeric parity.
- Lock 24: Verify numeric parity.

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
