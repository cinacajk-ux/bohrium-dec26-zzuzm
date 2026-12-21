---
name: zzu-bilingual-terminology
description: "Rule-engine workflow for auditing, offline building and maintaining a bilingual (Chinese-English) scientific terminology base in materials characterization and electrochemistry, with source-card evidence, a pending table and a change log."
---

# 专业领域中英术语库建设 (`zzu-bilingual-terminology` / `challenge-4ca18f1d`)

## 0. Scope
The package carries a seed library of **36 terms in materials characterization and electrochemistry** (gas physisorption, pore classes, voltammetry, impedance spectroscopy, XPS/XRD/TEM, electrocatalysis) with ten sources `M001`-`M010`. It is an *example resource and a working method*: the skill must work for any domain the case declares, and must say clearly which domain it covered.

The challenge has no hidden items; three public stages are judged on what is written to disk:

| Stage | Task | What must be produced |
| :--- | :--- | :--- |
| C01 | audit an existing library (7-row simulated table with duplicates, doubtful pairs and an unsourced old note) | cleaned table, pending table, per-item problems, revision rationale |
| C02 | build a new library from a brief (6 concept topics) and literature excerpts, no ready-made answers | new table with evidence, pending items, an honest statement of the search scope actually done |
| C03 | maintain an old table with six public requests (check a pore-volume pair, merge duplicate word forms, handle two entries of the same paper, check a pore-width boundary, try a new hysteresis-loop term, explain the effect of a missing full text) | new version, pending items, `changes.json` with before/after and merge targets, stable IDs |

## 1. Files in this package
- `resources/existing-library.json`, `existing-evidence.json`, `sources.json`, `provenance.json`, `pending-verification.json`, `public_task/input.json`, `run_record.json` : seed material (declared as example, version in `provenance.json`).
- `resources/source-cards/M001.md` ... `M010.md` : bibliographic card plus bullet rows `- English | 中文 | "short excerpt" | locator` that the pipeline parses.
- `config/c01_c03_rubric.md`, `config/termbase_schema.md`, `config/rules.yaml` : rubric reading, field definitions and rule list.
- `tools/pipeline.py` : `scan`, `run`, `verify`.

## 2. Rules
**T1 Evidence first.** A pair enters the confirmed table only with a source id, a short verbatim excerpt and a locator. Keyword presence is not a definition.
**T2 Pending, not padded.** Disputed, unsourced or full-text-dependent terms go to the pending table with a reason and the evidence that would settle them. Never fill a quota with guesses.
**T3 Merge with a reason.** Duplicate word forms are merged only after normalization (case, hyphens, spacing) shows they are the same concept; log `merged_into` and the rationale.
**T4 Stable IDs.** An ID, once issued, is never reused or deleted. Merged entries stay in the table with `status: merged` and `merged_into`.
**T5 Offline honesty.** Local excerpts are the only material. Say "built offline from the provided cards"; never claim an online search.
**T6 Boundaries.** Every entry carries `usage_boundary` (where the term is valid, for example the IUPAC pore classes).
**T7 No secrets, no binaries.** Text files only.

## 3. Procedure
### Stage A discover
Read `/input/task.md`, `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`; note the required fields. Run
```bash
python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json
```
### Stage B run the stage logic
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/output/result.json
```
The stage is detected from the files (`change-requests.json` -> C03, `brief.json` -> C02, otherwise C01) or fixed with `--case c01|c02|c03`.
- **C01** `audit_library`: merges duplicate EN/ZH forms (reports `merged_into`), moves unlinked or incomplete rows to `pending-verification.json`, writes `library.json`, `audit_issues.json`, `termbase.csv`.
- **C02** `build_from_cards`: matches each brief topic against the bullet rows of the source cards, writes `library.json` + `evidence.json` for matches and pending rows for the rest; result carries `offline_only: true` and a scope note.
- **C03** `apply_change_requests`: starts from the old table, keeps all IDs, applies update/merge/add, defers requests that need a missing full text, writes `changes.json` with `request_id`, `action`, `term_id`, `before`, `after`, `merged_into`, `rationale`; result carries `stable_ids`.
### Stage C reason over the output
The script is a deterministic helper. You still read each pending row, decide what evidence is lacking, and write the explanatory notes (why a pair is doubtful, what a boundary means) in the final `result.json`.
### Stage D verify
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```
Require `"passed": true`.

## 4. Failure-mode matrix
| Situation | Handling |
| :--- | :--- |
| Same paper listed twice with different titles/links | keep one entry, log the merge, keep both links as evidence locators |
| Chinese form differs but concept identical | keep the better-supported form, list the variant under the same ID |
| Pair found only in an old note without source | pending, reason "no verifiable source" |
| Request needs a full text that is not shipped | defer, state the effect of the missing text on the conclusion |
| New term proposed without card evidence | defer, never add |
| Boundary value (for example a pore-width limit) differs between cards | keep both with locators, state which classification applies where, mark disputed if unresolved |

## 5. Output checklist
- [ ] `library.json`, `pending-verification.json`, `changes.json` (C03), `evidence.json` (C02), `audit_issues.json` (C01)
- [ ] every confirmed entry: id, en, zh, source_id, status, usage_boundary
- [ ] every pending entry: reason and required evidence
- [ ] C02 states `offline_only`; C03 states `stable_ids`
- [ ] `result.json` has exact `case_id` and all required fields; `verify` passed

## 6. Worked Examples (C01 / C02 / C03)
- **C01 (Materials Old Table Audit)**: `T002` ("BET Surface Area" / "BET比表面积") and `T002b` ("bet surface area") normalize to `"bet surface area"`; `audit_library` merges `T002b` into `T002` and records `merged_into: T002`. An old note `"Overpotential"` without `source_id` is routed to `pending-verification.json` with `reason: no verifiable source evidence`.
- **C02 (Offline Build)**: `brief.json` lists 6 electrochemistry topics (`Overpotential`, `Tafel Slope`, `Charge-Transfer Resistance`, ...). `build_from_cards` parses `source-cards/M003.md` and `M007.md`, attaches verbatim quotes + locators, and sets `offline_only: true`.
- **C03 (Maintenance)**: `change-requests.json` requests verifying `Pore Volume` (`T006`), merging duplicates, checking `Pore Width Boundary` (`2 nm / 50 nm` IUPAC), and adding `Hysteresis Loop` while noting missing full-text PDFs. Every request gets an explicit entry in `changes.json` with `stable_ids: true`.

## 3. C01 / C02 / C03 Output Contract & Edge-Case Playbook
- **C01 Audit**: Normalize case/hyphens/spaces to flag duplicates, route doubtful pairs & unsourced notes to `pending_verification` with explicit rationale.
- **C02 New Library**: Extract 6 concept topics from local source cards with verbatim excerpt + locator + `usage_boundary` + honest offline search-scope disclosure.
- **C03 Maintenance**: Handle all 6 requests: pore-volume verification, duplicate merge (`status: merged`, `merged_into`, stable IDs), dual entries from one paper, IUPAC pore-width boundaries (`< 2 nm` micropore, `2–50 nm` mesopore, `> 50 nm` macropore), hysteresis-loop triage, and missing full-text limitation.
