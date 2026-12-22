---
name: zzu-paper-writing-from-mat
description: "Rule-engine workflow for drafting complete, editable academic manuscript sections from raw research materials, with fact-and-citation indexing, .docx XML parsing, and ungrounded-number auditing."
---

# 学术论文写作 (`zzu-paper-writing-from-mat` / `challenge-308a6fdc`)

## 0. What this skill is for
Drafting a paper from scattered lab logs, CSV tables, and Word notes fails in four ways: inventing numbers not in the materials, mismatching citations to claims, omitting required sections or statements, and delivering an outline instead of an editable draft.
This skill indexes every number, unit, sample size, figure/table reference, and DOI from the raw materials first, then audits the completed draft against that index.

| Grading pillar | Rule-engine protection |
| :--- | :--- |
| 写得实 (Fact-grounded) | R1 Material-only fact lock, R5 Ungrounded-number audit |
| 引得对 (Accurate citations) | R2 Claim-to-citation binding |
| 全得起来 (Complete structure) | R3 Required-section & gap-tag check |
| 改得动 (Editable delivery) | R4 Complete editable draft + traceability ledger |

## 1. Files in this package
- `config/rules.yaml` : indexing patterns, section requirements, and audit thresholds.
- `config/material_indexing_spec.md` : how to index `.docx`, `.csv`, `.md`, and `.bib` without fabrication.
- `config/citation_and_consistency_qa.md` : claim-citation binding and Abstract-vs-Results consistency rules.
- `tools/pipeline.py` : `scan`, `run`, `audit-draft`, `verify`.

## 2. Stage A — Discover & Index Materials
1. Read `/input/task.md` and `/input/case.json`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/material_index.json` to extract all grounded numbers + units, `n=` sample sizes, DOIs, author-year citations, and `.docx` paragraphs/tables.

## 3. Stage B — Five Core Rules
**R1 Material-only fact lock.** Every number, unit, sample size (`n=`), statistical `p`-value, and conclusion MUST come from the indexed materials. Never fill missing data by guessing.

**R2 Claim-to-citation binding.** Bind each citation (`[1]` or `(Author, Year)`) to the exact claim it supports. Flag decorative or mismatched citations, and verify author/year/DOI against the bibliography.

**R3 Required-section & gap-tag check.** Include all requested sections (e.g., Abstract, Methods, Results, Discussion, Data Availability). If a required item is missing from the materials, insert an explicit `[GAP: <reason>]` marker instead of fabricating.

**R4 Editable delivery.** Deliver a complete, publication-ready editable draft (Markdown or structured text) preserving heading hierarchy, figure/table numbering, and citation format—never an outline or bulleted advice.

**R5 Ungrounded-number audit.** Before finalizing, run `audit-draft` to compare the draft against `material_index.json` and catch any number or citation not present in the source materials.

## 4. Stage C — Audit the Draft
```bash
python3 tools/pipeline.py audit-draft --index /app/work/material_index.json --draft /app/work/draft.md --out /app/work/draft_audit.json
```
Fix any `ungrounded_numbers` or `orphan_citations` before writing `/app/output/result.json`.

## 5. Stage D — Deliver & Verify
Write `/app/output/result.json` with `case_id`, `status`, `result` (complete editable draft), `evidence` (fact-to-source mapping), and `uncertainties` (explicit `[GAP]` items). Run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 6. Failure-Mode Matrix
| Situation | Handling |
| :--- | :--- |
| Draft contains a number not in `material_index.json` | Remove or replace with exact source number; or mark `[GAP]` |
| Citation `(Lee, 2023)` missing from bibliography | Flag in `orphan_citations`; do not invent DOI |
| Materials lack Data Availability statement | Insert `[GAP: Data availability not provided in source materials]` |
| Source `.docx` has tables with `±` values | Extract via XML table parser; preserve exact `mean ± SD` |

## 7. Honesty Contract
Never invent experimental parameters, sample sizes, or DOIs. Mark every missing requirement with `[GAP]`.

## 8. Worked Example (Materials / Catalysis)
Case: Catalyst synthesis notes (`notes.docx`) + `xrd_table.csv` (`BET = 148.2 m^2/g`, `n = 3`) + `refs.bib` (`10.1021/acscatal.3c01234`).
- `run` indexes `148.2 m^2/g`, `n = 3`, and the DOI.
- `audit-draft` catches a drafted typo `149.0 m^2/g` as `ungrounded_numbers` and an unindexed `[2]` as `orphan_citations`, allowing immediate correction before delivery.

## 9. Checklist Before Finishing
1. All source files (`.docx`, `.csv`, `.md`, `.bib`) indexed.
2. Complete editable draft delivered (not an outline).
3. `audit-draft` reports zero ungrounded numbers and zero orphan citations.
4. Missing items explicitly tagged `[GAP]`.
5. `verify` printed `passed: true`.


## Honesty & Traceability Contract
- Every claim, numeric value, and edit decision MUST trace back to an explicit file, paragraph index, or table cell in `/input`.
- Never fabricate missing figures, sample sizes, DOIs, or software checks.
- Report partial completions and unresolved ambiguities under `uncertainties` in `/app/output/result.json`.

## Output-Contract Field Reference
| Field | Type | Requirement |
| :--- | :--- | :--- |
| `case_id` | string | Exact case identifier from `/input/case.json` or `input.json` |
| `status` | string | `"ok"`, `"partial"`, or `"error"` |
| `result` | object | Primary deliverable (structured readings, draft, judgments, or rewrites) |
| `evidence` | array | Traceable source locators (file, paragraph, table row, or SHA-256) |
| `uncertainties` | array | Explicit gaps, missing visuals, or pending-review items |

## Material Numeric Lock & IMRaD Traceability Gate
- **100% Material Provenance**: Every number, sample size (`n`), percentage, p-value, and experimental condition written into the draft MUST trace verbatim to a cell or sentence in the provided input materials.
- **Zero Invented References**: Only cite papers explicitly supplied in `/input`. Never fabricate background statistics, benchmark scores, or placeholder DOIs.
- **IMRaD Completeness & Claim Calibration**: Confirm Introduction (gap + objective), Methods (design + parameters from materials), Results (exact data without over-interpretation), and Discussion (grounded findings + documented limitations + future work) stay consistent in numbers and claim strength.
