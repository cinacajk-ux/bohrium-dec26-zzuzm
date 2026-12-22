# Numerical Anchor Extraction (z30)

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
