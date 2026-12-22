# Multi-Source Conflict Resolution & Confidence Rubric (z20)

## 1. Sub-Claim Evidence Matrix Schema
| Field | Description |
| :--- | :--- |
| `claim_id` | Stable identifier (`C1`, `C2`, ...) |
| `statement` | Atomic falsifiable proposition |
| `supporting_docs` | List of `{doc_id, locator, verbatim_excerpt}` |
| `contradicting_docs` | List of `{doc_id, locator, verbatim_excerpt}` |
| `conflict_cause` | `design_diff` / `dataset_diff` / `protocol_diff` / `sample_size` / `none` |
| `confidence` | `high` / `moderate` / `low` / `insufficient_evidence` |

## 2. Hard Non-Fabrication Boundaries
- Never invent a consensus when sources conflict on direction or magnitude.
- Separate directly supported conclusions from open hypotheses and concrete knowledge gaps.
- Always state finite-corpus scope; never claim exhaustive field-wide coverage.
