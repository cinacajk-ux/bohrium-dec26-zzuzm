---
name: zzu-argument-consistency
description: "Rule-engine workflow auditing cross-section numerical consistency, causal logic jumps and scope over-reach in a manuscript, and returning zero findings for consistent drafts."
---

# Argument Consistency Audit (`zzu-argument-consistency` / `challenge-16d4414d`)

## 0. What this skill is for
Argument audits go wrong in two opposite ways: they miss a sample size that silently changes between Abstract and Methods, or they invent defects in a clean draft to look thorough.
This skill extracts numerical anchors per section, compares them, checks causal wording against study design, and compares claim breadth with the stated sample. A consistent draft yields `finding_count: 0`.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `ArgumentAuditor`.
- `config/rules.yaml` : severity mapping.
- `config/anchor_extraction_guide.md` : what counts as a numerical anchor.
- `config/zero_defect_policy.md` : when to report nothing.
- `samples/sample_input.json` : minimal example.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Find the manuscript (`case.json` `sections`/`manuscript` or `.md`/`.txt`).
### Step 2 - Audit
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/audit.json
```
Read `findings`, `numerical_anchors` and `sections_found`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Compare anchors across sections.** Primary n (`n=120`, `120 patients`) and headline metrics are compared between Abstract, Methods, Results and Discussion. A different primary n without an exclusion explanation is a major `n_mismatch`.

**R2 Metrics must agree.** The same metric (accuracy, AUC, F1 ...) reported with values more than 0.5 apart in different sections is a `metric_conflict`.

**R3 Causal wording needs causal design.** Correlational or observational design plus `causes`, `proves`, `leads to` is a `logic_jump`.

**R4 Claim breadth must match sample.** Single-centre, in-vitro or mouse methods with 'all patients' or 'universal' claims is `scope_overreach` (minor).

**R5 Report zero when consistent.** Do not manufacture findings. An empty `findings` list with `finding_count: 0` is the correct result for a coherent draft.

**R6 Quote anchors.** Every finding lists the sections involved so the reviewer can jump to the text.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` / `partial` |
| `finding_count` | integer | number of findings, may be 0 |
| `findings` | array | type, severity, detail, anchors |
| `numerical_anchors` | object | primary n per section |
| `sections_found` | array | sections detected |

## 5. Worked example
Abstract says n=120, Methods says n=98, Discussion says the drug 'causes' improvement in an observational cohort.
```json
{"sections": {"abstract": "n = 120 patients", "methods": "retrospective cohort, n = 98 patients", "discussion": "the drug causes recovery"}}
```
Expected engine output (abridged):
```json
{"finding_count": 2, "findings": [{"type": "n_mismatch"}, {"type": "logic_jump"}]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| No section headings found | Treat the whole text as one `body` section; report that anchors cannot be compared across sections |
| n differs because of exclusions | Do not flag when the text explains dropouts or analysed subsets |
| Draft is consistent | Return `finding_count: 0` |
| Chinese manuscript | Search for 例数/样本量 patterns and report anchors verbatim |
| Metric appears once | Nothing to compare; no finding |
| Causal word in a quoted hypothesis | Do not flag when the sentence is framed as a hypothesis |

## 7. Checklist before finishing
1. Sections located
2. Anchors compared pairwise
3. Causal wording checked against design
4. Scope checked against sample
5. Zero-finding case handled
6. `verify` printed `passed: true`

## 8. Reference tables

### Numerical Anchor Extraction (z30)

Anchors are numbers that a reader would carry from one section to another.

| Anchor | Pattern examples | Compared across |
| :--- | :--- | :--- |
| Sample size | `n = 120`, `120 participants` | Abstract, Methods, Results |
| Headline metric | `accuracy 91.2%`, `AUC of 0.88` | Abstract, Results, Discussion |
| Effect statement | `reduced by 30%` | Results, Discussion |

Rules: take the largest n in a section as its primary n; ignore n that is introduced by `of whom`, `subgroup`, `excluded` or `analysed`; compare metrics only when the metric name is identical.

## Section aliases
Treat `Materials and Methods`, `Method` and `Methods` as one section; `Conclusion(s)` closes the paper and is compared with the Abstract. When headings are missing the whole text becomes a single `body` section and cross-section checks are skipped with a note, because comparing a section with itself proves nothing.
Units and rounding: 95% and 95.0% are the same value; 0.95 and 95% are the same metric reported on different scales and should be normalised before comparison.
Counts written in words (`one hundred twenty`) are not parsed; list them under `uncertainties` when suspected.

### Zero-Defect Policy (z30)

A clean draft must produce `finding_count: 0`. Before reporting a finding ask:
1. Is the discrepancy explained in the text (dropout, subgroup, different time point)?
2. Do both numbers refer to the same population and metric?
3. Is the causal word part of a stated hypothesis or of a cited prior claim?
If any answer is yes, do not report. False positives cost as much as misses.

## Worked contrast
- Inconsistent: Abstract `n = 120`, Methods `n = 98`, no dropout sentence -> `n_mismatch` (major).
- Consistent: Abstract `n = 120`, Methods `n = 120 enrolled, 98 analysed after exclusions` -> no finding.
- Hypothesis wording: 'we hypothesise that X causes Y' in an observational study is not a `logic_jump`; 'X causes Y' as a result statement is.
Keep the evidence short: section names plus the two conflicting values are enough for the reviewer.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
