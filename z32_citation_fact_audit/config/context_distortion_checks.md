# Context Distortion Checks (z32)

| Pattern | Evidence in reference text | Evidence in citing sentence | Label |
| :--- | :--- | :--- | :--- |
| Secondary as primary | review, survey, meta-analysis | proved, demonstrated, we found | secondary_cited_as_primary_evidence |
| Negative as support | no significant, failed to, did not | supports, confirms, consistent with | negative_result_cited_as_support |

These are heuristics: quote the sentence, state the doubt, and let the author decide. Do not assert that a paper says something you cannot read.

## Edge handling
Numbered and author-year styles can coexist in one paper; run both matchers and report each list separately. A reference line that starts with a number but is really a year (for example `2020. Title`) is parsed as numeric key 2020: flag it under `uncertainties` instead of treating it as an orphan.
Never mark a citation correct just because a reference with the same number exists; the author and year must also agree when both are visible.
When a bibliography entry is a preprint (arXiv/bioRxiv), note its version/date and flag if a peer-reviewed journal version exists.
For any retracted or corrected reference detected in the bibliography, flag every in-text sentence that relies on it for immediate author verification.
