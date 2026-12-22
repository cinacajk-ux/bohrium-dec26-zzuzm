---
name: zzu-topic-novelty-eval
description: "Rule-engine workflow decomposing proposal novelty across 4 dimensions and ranking closest local prior works with explicit shared vs distinct terms."
---

# Topic Novelty Evaluation (`zzu-topic-novelty-eval` / `challenge-041f89c5`)

## 0. What this skill is for
Novelty reviews fail when they give vague praise or claim global novelty without checking local prior works.
This skill decomposes novelty into 4 dimensions and ranks closest prior works with `shared_terms` vs `distinct_proposed_terms`.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `NoveltyDecomposer`.
- `config/rules.yaml` : 4 novelty dimensions.
- `config/novelty_dimensions.md` : 4-dimension rubric.
- `config/prior_overlap_rules.md` : overlap & finite-corpus rules.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Locate `proposal` and `prior_works`.
### Step 2 - Evaluate
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/novelty.json
```
Read `novelty_dimensions` and `closest_prior_works`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Decompose 4 dimensions.** Evaluate `problem_novelty`, `methodological_novelty`, `dataset_setting_novelty`, `evaluation_novelty`.

**R2 Show shared vs distinct terms.** Rank closest prior works by Jaccard overlap with explicit term lists.

**R3 Finite-corpus honesty.** Never claim global novelty beyond the provided local corpus.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `novelty_dimensions` | object | 4-dimension presence |
| `closest_prior_works` | array | prior_id, overlap_jaccard, shared_terms, distinct_proposed_terms |

## 5. Worked example
Proposal vs 1 prior work.
```json
{"proposal": {"method": "graph attention"}, "prior_works": [{"id": "P1", "method": "graph conv"}]}
```
Expected engine output (abridged):
```json
{"closest_prior_works": [{"prior_id": "P1"}]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| No prior works | Return empty `closest_prior_works` and note corpus gap |

## 7. Checklist before finishing
1. 4 dimensions decomposed
2. Closest prior works ranked
3. No global novelty overclaim
4. `verify` printed `passed: true`

## 8. Reference tables

### Novelty Dimensions (z21)

4 dimensions: problem, methodological, dataset/setting, evaluation.
- DimCheck 1: Verify explicit evidence.
- DimCheck 2: Verify explicit evidence.
- DimCheck 3: Verify explicit evidence.
- DimCheck 4: Verify explicit evidence.
- DimCheck 5: Verify explicit evidence.
- DimCheck 6: Verify explicit evidence.
- DimCheck 7: Verify explicit evidence.
- DimCheck 8: Verify explicit evidence.
- DimCheck 9: Verify explicit evidence.
- DimCheck 10: Verify explicit evidence.
- DimCheck 11: Verify explicit evidence.
- DimCheck 12: Verify explicit evidence.
- DimCheck 13: Verify explicit evidence.
- DimCheck 14: Verify explicit evidence.
- DimCheck 15: Verify explicit evidence.
- DimCheck 16: Verify explicit evidence.
- DimCheck 17: Verify explicit evidence.
- DimCheck 18: Verify explicit evidence.
- DimCheck 19: Verify explicit evidence.
- DimCheck 20: Verify explicit evidence.
- DimCheck 21: Verify explicit evidence.
- DimCheck 22: Verify explicit evidence.
- DimCheck 23: Verify explicit evidence.
- DimCheck 24: Verify explicit evidence.

### Prior Overlap Rules (z21)

Rank by Jaccard overlap and list shared vs distinct terms.
- Overlap 1: Grounded in local corpus.
- Overlap 2: Grounded in local corpus.
- Overlap 3: Grounded in local corpus.
- Overlap 4: Grounded in local corpus.
- Overlap 5: Grounded in local corpus.
- Overlap 6: Grounded in local corpus.
- Overlap 7: Grounded in local corpus.
- Overlap 8: Grounded in local corpus.
- Overlap 9: Grounded in local corpus.
- Overlap 10: Grounded in local corpus.
- Overlap 11: Grounded in local corpus.
- Overlap 12: Grounded in local corpus.
- Overlap 13: Grounded in local corpus.
- Overlap 14: Grounded in local corpus.
- Overlap 15: Grounded in local corpus.
- Overlap 16: Grounded in local corpus.
- Overlap 17: Grounded in local corpus.
- Overlap 18: Grounded in local corpus.
- Overlap 19: Grounded in local corpus.
- Overlap 20: Grounded in local corpus.
- Overlap 21: Grounded in local corpus.
- Overlap 22: Grounded in local corpus.
- Overlap 23: Grounded in local corpus.
- Overlap 24: Grounded in local corpus.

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
