---
name: zzu-method-stat-review
description: "Rule-engine workflow reviewing study design, sample-size justification, test assumptions, effect sizes, multiplicity and data leakage, with graded findings and concrete fixes."
---

# Methods and Statistics Review (`zzu-method-stat-review` / `challenge-9e7302fd`)

## 0. What this skill is for
A statistical review fails when it comments on style instead of method. The recurring defects are missing randomization, no sample-size rationale, parametric tests without assumption checks, bare p-values, uncorrected multiple testing and preprocessing leakage.
This skill checks each of these with an explicit rule, grades every finding major or minor, and attaches an actionable fix.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `MethodStatReviewer`.
- `config/rules.yaml` : severity mapping.
- `config/design_and_assumption_checks.md` : design and assumption rules.
- `config/effect_size_and_multiplicity.md` : reporting rules for p-values.
- `samples/sample_input.json` : minimal example.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Locate the manuscript text.
### Step 2 - Review
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/review.json
```
Read `review_items`, `major_count`, `overall_recommendation`.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Design first.** Group comparisons without randomization (major), blinding (minor) or a control arm (major) are flagged.

**R2 Sample size must be justified.** No power analysis or sample-size rationale is a major finding.

**R3 Assumptions before parametric tests.** t-test, ANOVA, regression or Pearson without normality or variance checks is major.

**R4 No bare p-values.** A p-value with no effect size or 95% CI within 160 characters is major; ask for both.

**R5 Correct for multiplicity.** Three or more p-values with no Bonferroni, Holm, Tukey or FDR mention is major.

**R6 Guard against leakage.** Feature selection, normalisation or imputation fitted on the whole dataset before the split is major.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `review_items` | array | code, severity, evidence, fix |
| `major_count` | integer | major findings |
| `minor_count` | integer | minor findings |
| `overall_recommendation` | string | `major_revision`, `minor_revision` or `accept_as_is` |

## 5. Worked example
A two-group study reports p < 0.05 three times with a t-test and no other detail.
```json
{"manuscript": "We compared treatment and control groups with a t-test. p < 0.05 for A, p < 0.01 for B, p < 0.03 for C."}
```
Expected engine output (abridged):
```json
{"major_count": 5, "overall_recommendation": "major_revision"}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| Text states the study was randomized | Do not flag NO_RANDOMIZATION |
| Effect size given in a table | If the table caption is in the text window the p-value is not bare |
| Non-parametric test used | Assumption rule does not fire |
| Only two p-values | Multiplicity rule needs three |
| No methods text at all | Report `partial` and list missing evidence |
| Machine-learning paper | Apply the leakage rule; skip randomization wording unless groups are compared |

## 7. Checklist before finishing
1. Design rules applied
2. Sample-size rationale searched
3. Assumptions checked
4. Every p-value paired with an effect size
5. Multiplicity checked
6. `verify` printed `passed: true`

## 8. Reference tables

### Design and Assumption Checks (z31)

| Check | Trigger | Severity | Fix to request |
| :--- | :--- | :--- | :--- |
| Randomization | groups/arms compared, no `random` | major | state sequence generation and concealment |
| Blinding | groups compared, no `blind/mask` | minor | describe or justify |
| Control arm | no control/placebo/comparator | major | add control or justify single-arm |
| Sample size | no power analysis | major | alpha, power, expected effect, n |
| Assumptions | parametric test without checks | major | Shapiro-Wilk, Levene or rank test |

## Severity guidance
Major means the conclusion cannot be trusted until fixed (no control, no correction for many tests, leakage). Minor means the study is interpretable but weaker (no blinding where outcomes are objective). When unsure choose minor and say what evidence would make it major.
Do not penalise a design for lacking randomization when the text states it is an observational or retrospective study; ask instead for confounder adjustment.
Always check whether subgroup analyses were pre-specified or post-hoc; post-hoc subgroup claims without multiplicity adjustment must be flagged as exploratory only.

### Effect Sizes and Multiplicity (z31)

Every p-value needs a magnitude: Cohen's d / Hedges' g for means, odds or hazard ratio with 95% CI for binary or time-to-event, eta squared for ANOVA.
With three or more tests state the family and the correction: Bonferroni (conservative), Holm (uniformly better), Benjamini-Hochberg (FDR, exploratory work). Report adjusted p-values next to the raw ones.
Leakage: any step that learns from data (scaling, imputation, feature selection, hyper-parameter search) must be fitted on training folds only.

## Reporting template
For each finding write: the code, one quoted sentence as evidence, why it matters (bias, power, inflated type-I error) and a single concrete fix. Prefer 'report the 95% CI of the mean difference next to p' over 'improve statistics'.
Recommendation rule: two or more major items -> `major_revision`; only minor items -> `minor_revision`; none -> `accept_as_is`.
Always verify whether confidence intervals and exact p-values (rather than thresholds like p < 0.05 alone) are provided in the Results text and tables.
When multiple primary endpoints are tested in parallel, explicitly state the family-wise error rate or false-discovery-rate control procedure used across all endpoints.

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
