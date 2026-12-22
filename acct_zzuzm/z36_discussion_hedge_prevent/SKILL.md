---
name: zzu-discussion-hedge-prevent
description: "Rule-engine workflow for drafting Discussion sections from research records and source-tagged outlines, preventing unverified questions from becoming stated defects and enforcing clean body-only prose."
---

# 讨论起草中的冗余防御性表达预防 (`zzu-discussion-hedge-prevent` / `challenge-b54a152b`)

## 0. What this skill is for
When drafting a Discussion from research records and a collaborator's outline, two failures happen immediately:
1. An unverified collaborator question ("会不会还有别的因素？") gets written as an established defect of the study.
2. Unsupported caveats get sprinkled in, making solid findings sound doubtful—or internal source-mapping tables leak into the final Discussion prose.

This skill triages every outline item into 4 buckets before drafting, enforces the exact word/character budget, and gates the final Discussion body so it is clean, editable prose.

| Grading dimension (`T = 0.4R + 0.2V + 0.4S`) | Rule-engine protection |
| :--- | :--- |
| R1 Hedge prevention (40) | R1 4-bucket outline triage |
| R2 Necessary bounds (30) | R2 Verified-limit & null-result retention |
| R3 Fact & evidence strength (20) | R3 Record-grounded numbers |
| R4 Usability & delivery (10) | R4 Body-only gatekeeper + word budget |

## 1. Files in this package
- `config/rules.yaml` : 4-bucket outline tags, word-budget rules, and forbidden prose-leak patterns.
- `config/outline_triage_spec.md` : how to separate confirmed facts, verified limits, unverified queries, and future work.
- `config/clean_prose_gate.md` : body-only delivery rule (no leaked source tables or self-eval tables).
- `tools/pipeline.py` : `scan`, `run`, `check-draft`, `verify`.

## 2. Stage A — Discover & Triage Outline
1. Read `environment/cases/C0X/input.json` (or `/input/case.json`) and `environment/common/output-requirements.md`.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/blueprint.json` to classify every outline item into:
   - `CONFIRMED_FACT` -> state clearly with conditions & numbers.
   - `VERIFIED_LIMITATION` -> retain faithfully.
   - `UNVERIFIED_QUERY` -> **NEVER** write as an established defect of the study.
   - `FUTURE_DIRECTION` -> frame as forward-looking suggestion.

## 3. Stage B — Four Core Rules
**R1 Never turn unverified queries into stated defects.** A collaborator's open question is not a confirmed flaw.

**R2 Keep verified limits & negative results.** Retain real design boundaries without blanket distrust.

**R3 Respect word/character budget.** Stay strictly within `min_words`–`max_words` (or CJK character range).

**R4 Body-only delivery.** **CRITICAL**: Deliver complete, editable Discussion prose ONLY. Keep source-mapping tables and run logs in `/app/work/`—never append source tables or self-evaluation tables to the Discussion body.

## 4. Stage C — Gate the Draft Body
```bash
python3 tools/pipeline.py check-draft --blueprint /app/work/blueprint.json --draft /app/work/discussion_body.txt --out /app/work/gate.json
```
Confirm `within_budget == True`, `leaked_tables == []`, and `unverified_as_defect == []`.

## 5. Stage D — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 6. Failure-Mode Matrix
| Situation | Handling |
| :--- | :--- |
| Outline item tagged `unverified`: "Could temperature affect X?" | Do NOT write "A major defect is temperature"; frame neutrally or omit |
| Draft appends `| Claim | Source |` table | Strip table from Discussion body; keep in `/app/work/` |
| Word count 220 vs budget `[80, 140]` | Tighten prose to fit `[80, 140]` |

## 7. Worked Example (Environmental Engineering)
Case: Wastewater adsorption study (`92.3%` removal, `pH 6.5`), outline has `unverified` note: *"Could trace humic acid compete?"*, word budget `[80, 140]`.
- `run` isolates the humic acid note as `UNVERIFIED_QUERY`.
- `check-draft` catches a draft that wrote `"本研究存在腐殖酸干扰的明显缺陷"` (`unverified_as_defect`) and appended a markdown source table, allowing immediate cleanup before delivery.

## 8. Checklist Before Finishing
1. Outline triaged into 4 buckets; zero unverified queries turned into defects.
2. Verified limitations & numbers retained.
3. Word/character count within budget.
4. Discussion body contains zero leaked source/self-eval tables.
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


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.
