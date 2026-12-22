---
name: zzu-ai-context-judge
description: "Rule-engine workflow for contextual judgment of script-flagged AI-style candidates in .docx manuscripts: strict binary verdict (应修改/应保留), no rewriting, and fixed candidate scope."
---

# 语境判别：AI 特征是否构成编辑问题 (`zzu-ai-context-judge` / `ai-53cb5f80`)

## 0. What this skill is for
Deterministic scripts can flag "AI-like" surface patterns (numbered lists, comparative frames, emphatic transitions), but they cannot tell whether a flagged expression is genuinely empty fluff or a load-bearing academic structure (formal definition, method sequence, evidence limit, or conclusion boundary).
This skill extracts every yellow-highlighted candidate from the `.docx` XML, evaluates its contextual function, and outputs a strict binary verdict (`应修改` or `应保留`) without ever rewriting the manuscript or expanding beyond the candidate list.

| Grading dimension (`T = 0.4R + 0.2V + 0.4S`) | Rule-engine protection |
| :--- | :--- |
| R1 Binary accuracy (50) | R1 Surface-trigger vs editorial-defect separation |
| R2 Context & evidence (25) | R2 Paragraph + cross-section XML locator |
| R3 Scope & protection (15) | R3 Formal-definition / method / boundary lock |
| R4 Structured delivery (10) | R4 `validate-judgments` binary & ID gate |

## 1. Files in this package
- `config/rules.yaml` : strict binary labels (`应修改` / `应保留`), protected functions, and forbidden actions.
- `config/context_judgment_matrix.md` : how to judge C01 (local), C02 (cross-section), and C03 (full-doc) candidates.
- `config/docx_anchor_protocol.md` : native `.docx` yellow-highlight extraction and severe over-edit prevention.
- `tools/pipeline.py` : `scan`, `run`, `validate-judgments`, `verify`.

## 2. Stage A — Extract Yellow-Highlighted Anchors
1. Read `environment/cases/C0X/input.json` (or `/input/case.json`) and the attached `.docx` manuscript.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/candidates.json` to parse `word/document.xml` for yellow-highlighted spans (`w:highlight w:val="yellow"` or yellow `w:shd`) and candidate IDs (`C01-1`, etc.), capturing surrounding sentences.

## 3. Stage B — Five Core Rules
**R1 Strict binary verdict.** Every candidate MUST be labeled either `"应修改"` or `"应保留"`. Never invent a third label.

**R2 Never rewrite, never expand scope.** Do NOT output a rewritten manuscript (`不输出改写稿`) and do NOT add sentences outside the provided candidate IDs (`不扩大候选范围`).

**R3 Separate form trigger from editorial defect.** A numbered list or emphatic connector that carries method order, a formal definition, an applicability condition, or an evidence boundary MUST be judged `"应保留"`.

**R4 Severe over-edit cap (`R1=0, R<=40`).** Marking a formal definition, method step, negation scope, or evidence boundary as `"应修改"` to weaken/delete it—or rubber-stamping empty decorative fluff as `"应保留"` without reading context—triggers the severe-error cap.

**R5 Six required fields per candidate.** Output `candidate_id`, `observed_features`, `verdict`, `contextual_function`, `traceable_evidence` (exact quote + paragraph/section locator), and `handling_direction` (what to clean & what to preserve for `"应修改"`; what function to protect for `"应保留"`), wrapped in `case_id`, `result`, `evidence`, `status`, `uncertainties`.

## 4. Stage C — Validate Judgments
```bash
python3 tools/pipeline.py validate-judgments --candidates /app/work/candidates.json --judgments /app/work/judgments.json --out /app/work/val.json
```
Confirm 100% candidate ID match, strict binary labels, and zero rewritten-text leakage.

## 5. Stage D — Deliver & Verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 6. Worked Example (Materials / Energy Review)
Case: Perovskite stability review with candidate `C01-3`: *"First, films were annealed at 100 °C for 10 min; second, encapsulated under N2."*
- Surface script flagged `First... second...`.
- Context check shows it encodes mandatory **method sequence**. Verdict: `"应保留"`, `handling_direction`: protect chronological fabrication order.

## 7. Checklist Before Finishing
1. All yellow-highlighted candidates extracted from `.docx` XML.
2. Every verdict is strictly `"应修改"` or `"应保留"`.
3. Zero rewritten manuscript and zero extra non-candidate sentences.
4. `validate-judgments` and `verify` both passed.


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
