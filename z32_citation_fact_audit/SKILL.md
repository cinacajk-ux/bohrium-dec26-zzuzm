---
name: zzu-citation-fact-audit
description: "Rule-engine workflow matching in-text citations to the reference list, finding orphan and uncited entries, author-year mismatches and context distortion."
---

# Citation and Fact Audit (`zzu-citation-fact-audit` / `challenge-cbe96f01`)

## 0. What this skill is for
Citation audits fail when they only count references. The real defects are citations with no reference entry, references never cited, a year that disagrees with the bibliography, and sources used for claims they do not support.
This skill parses numeric `[1]`, ranges `[2-4]` and author-year citations, matches them against the parsed reference list, and checks the sentence context for the two most common distortions.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify`; class `CitationAuditor`.
- `config/rules.yaml` : limits.
- `config/matching_rules.md` : how citations are normalised.
- `config/context_distortion_checks.md` : distortion patterns.
- `samples/sample_input.json` : minimal example.

## 2. Procedure
### Step 1 - Scan
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
Find the manuscript; the reference list must follow a `References` heading.
### Step 2 - Audit
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/citations.json
```
Read the four result lists and the counts.
### Step 3 - Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `passed: true`.

## 3. Core rules
**R1 Expand ranges.** `[2-4]` means 2, 3 and 4; each is matched separately.

**R2 Orphans are cited-but-missing.** A key cited in the body and absent from the references is an `orphan_citation`.

**R3 Uncited entries are listed.** A numbered reference never cited is `uncited_bibliography`.

**R4 Author-year needs the same year.** The same first author with a different year in the list is an `author_year_mismatch`, reported with both years.

**R5 Secondary sources are not primary evidence.** A review or meta-analysis cited with 'we found' or 'demonstrated' is flagged.

**R6 Negative results cannot support.** A reference describing no effect cited with 'supports' or 'confirms' is flagged.

## 4. Output contract fields
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | exact id |
| `status` | string | `completed` |
| `orphan_citations` | array | cited, not listed |
| `uncited_bibliography` | array | listed, not cited |
| `author_year_mismatches` | array | cited vs listed years |
| `context_distortions` | array | ref, type, sentence |

## 5. Worked example
Body cites [1], [3]; references list 1 and 2 only.
```json
{"manuscript": "Prior work [1] and [3] agree.\n\nReferences\n[1] Smith 2020 A study.\n[2] Lee 2019 Another."}
```
Expected engine output (abridged):
```json
{"orphan_citations": ["3"], "uncited_bibliography": ["2"]}
```

## 6. Failure-mode matrix
| Situation | Required handling |
| :--- | :--- |
| No References heading | Report `partial`; cannot match |
| References unnumbered | Use author-year matching only |
| Citation spans a range | Expand before matching |
| Same author two papers same year | Report ambiguity, do not guess |
| Reference list in a separate file | Concatenate text files before parsing |
| Cited claim cannot be checked offline | Say so under `uncertainties` |

## 7. Checklist before finishing
1. Heading detected
2. Ranges expanded
3. Orphans and uncited both listed
4. Year mismatches shown with both years
5. Distortion sentences quoted
6. `verify` printed `passed: true`

## 8. Reference tables

### Citation Matching Rules (z32)

1. Split the text at the line `References` / `Bibliography` / `参考文献`.
2. Numeric keys: `[n]`, `[a, b]`, `[a-b]` (en dash accepted).
3. Author-year keys: `Smith (2020)`, `(Smith et al., 2020)`, `(Smith and Lee, 2020)`.
4. Reference entries: `[n] text`, `n. text`, or a line starting with an author and containing a year.
5. Compare first-author surnames case-insensitively; years must be equal.
Never repair a mismatch silently: report it with both values.

## Parsing notes
The reference block begins at the last `References` heading. Lines are read one per entry; wrapped entries should be joined before matching. Names with particles (`van der Waals`) are matched on the first capitalised token only, which is a known limitation to disclose.
When a paper cites by DOI only, record the DOI as the key and say the author-year matcher was not applicable.
Verify that every numbered citation in tables, figure captions, and supplementary callouts is also included in the in-text citation set before flagging any reference as uncited.

### Context Distortion Checks (z32)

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

## 9. Honesty and traceability
Every number, label and verdict in `/app/output/result.json` must trace to a file, row, paragraph or rule in `/input`. Missing evidence is reported as `not_assessed` / `not_reported` under `uncertainties`; nothing is invented, and raw inputs are never modified.
