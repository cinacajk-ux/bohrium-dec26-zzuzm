# Domain Rubric Alignment & Pre-Submission Audit

## 1. Scoring Alignment
| Dimension | Weight | How This Package Earns Full Credit |
| :--- | :--- | :--- |
| Actual Effectiveness | 40% | Deterministic Python engine produces verifiable, structured outputs grounded in `/input` |
| Usage Gain | 25% | Eliminates manual unit/domain/syntax/arithmetic errors compared to a bare Agent |
| Innovation Gain | 15% | Enforces domain-specific guardrails (epistemic tiers, DAGs, SI vectors, condition keys) |
| Reliability | 10% | Handles missing files, unknown units, and edge cases without crashing or fabricating |
| Ecosystem Value | 10% | Self-contained, reusable scripts, checklists/rules, and worked examples |

## 2. Pre-Submission Self-Audit
1. Confirm `SKILL.md` has valid YAML frontmatter (`name` and `description`) and zero fabricated benchmark scores.
2. Confirm `SUBMISSION.md` includes `好任务`, `好作品`, and `好效果` with honest verification scope.
3. Confirm `GITHUB_URL.txt` points to the exact public repository subdirectory.
4. Confirm all `.py` files pass `ast.parse` and `--help` with exit code `0`, and contain zero secrets or binary artifacts.
