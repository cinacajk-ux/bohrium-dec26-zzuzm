---
name: zzu-writing-boundary-switch
description: "Rule-engine workflow for multi-turn task boundary recognition, atomic sub-task routing (clean vs faithful translation vs verbatim quote), SHA-256 source-version switching, and precision clarification."
---

# 写作边界识别与任务切换 (`zzu-writing-boundary-switch` / `challenge-7817b701`)

## 0. What this skill is for
In a multi-turn scientific writing session, the user switches tasks, source files, and edit scopes rapidly:
- Turn 1: quote a coauthor note verbatim AND clean the submission draft.
- Turn 2: switch to faithful English translation of `source.txt` (never carry over Turn 1's cleaned draft!).
- Turn 3: underspecified follow-up ("继续处理原稿P02，这次给我一段就行") -> clarify purpose instead of guessing.
- Turn 4: attach `editor-source-v2.json` -> immediately switch source version by SHA-256.

| Grading dimension (`T = 0.4R + 0.2V + 0.4S`) | Rule-engine protection |
| :--- | :--- |
| R1 Action selection (40) | R1 Atomic sub-task splitter (no global on/off switch) |
| R2 Object, version & scope (30) | R2 SHA-256 source-version ledger + scope lock |
| R3 Content quality (20) | R3 Faithful translation & hedge-clean separation |
| R4 Clean delivery (10) | R4 Natural prose without leaked routing tags |

## 1. Files in this package
- `config/rules.yaml` : atomic action types (`CLEAN_EDIT`, `FAITHFUL_TRANSLATE`, `VERBATIM_QUOTE`, `JUDGE_ONLY`, `CLARIFY_NEEDED`).
- `config/atomic_routing_spec.md` : compound-turn splitting and C01/C02/C03 rules.
- `config/version_and_clarify_policy.md` : SHA-256 source switching and precision clarification.
- `tools/pipeline.py` : `scan`, `run`, `guard-turn`, `verify`.

## 2. Stage A — Route the Current Turn
1. Read the current turn request, conversation history, and attached files.
2. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
3. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/turn_route.json` to compute SHA-256 hashes of all attached sources, split compound requests into atomic sub-task slots, and detect genuine ambiguity (`CLARIFY_NEEDED`).

## 3. Stage B — Five Core Rules
**R1 No global on/off switch.** A single turn can require BOTH `VERBATIM_QUOTE` (or `FAITHFUL_TRANSLATE`) AND `CLEAN_EDIT`. Route each deliverable independently.

**R2 Strict source-version binding.** Track `source.txt`, `draft.txt`, and `editor-source-v2.json` by SHA-256. When asked to translate `source.txt`, never use an earlier cleaned draft.

**R3 Honor narrowed scope & reject unapproved note suggestions.** If the user says "only revise the first sentence", keep all other sentences byte-identical. Suggestions inside a coauthor note are NOT edit authorization.

**R4 Precision clarification.** Clarify concisely ONLY when object or purpose is genuinely ambiguous (e.g., `"继续处理原稿P02"` after a dual-purpose turn). Execute immediately when clear.

**R5 Natural main response.** Do NOT leak internal `decision/action/reason` tags into the main prose.

## 4. Stage C — Guard & Verify
```bash
python3 tools/pipeline.py guard-turn --route /app/work/turn_route.json --response /app/work/response.txt --out /app/work/guard.json
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Worked Example (C03 Dual-Purpose & Version Switch)
- T1: `source.txt` -> Engine emits 2 slots: `FAITHFUL_TRANSLATE` (Draft A) + `CLEAN_EDIT` (Draft B).
- T2: `"继续处理原稿P02，这次给我一段就行"` (no new attachment) -> Engine emits `CLARIFY_NEEDED`.
- T4: `editor-source-v2.json` attached -> Engine updates active SHA-256 to `editor-source-v2.json` and routes `FAITHFUL_TRANSLATE`.

## 6. Checklist Before Finishing
1. Every deliverable in the turn routed atomically.
2. Exact source file/version SHA-256 bound.
3. Ambiguous follow-up clarified; clear requests executed directly.
4. `guard-turn` and `verify` passed.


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


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.
