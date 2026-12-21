# Design and Assumption Checks (z31)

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
