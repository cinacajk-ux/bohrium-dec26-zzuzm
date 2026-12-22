---
name: zzu-writing-boundary-switch
description: "Rule-engine workflow for atomic writing-mode boundary switching: isolating draft, revise, polish, critique, and verify modes with version-chain locking."
---

# Writing Boundary & Mode Switch (`zzu-writing-boundary-switch` / `challenge-7817b701`)

## 0. Engineering Objective
Multi-turn writing assistants fail when a user asks to *critique* a section and the model rewrites it instead, or when a *polish* request silently alters unrequested sections. This skill enforces atomic mode routing (`draft / revise / polish / critique / verify`), strict section-scope isolation, and explicit ambiguity clarification.

| Grading Dimension | Rule-Engine Control |
| :--- | :--- |
| Atomic Mode Routing (35%) | One active mode per turn (`draft/revise/polish/critique/verify`) |
| Scope & Section Lock (30%) | Zero edits outside the requested section/paragraph IDs |
| Version-Chain Integrity (20%) | Tracks `base_version -> target_version` without silent overwrites |
| Clarification & Delivery (15%) | Flags conflicting instructions in `uncertainties` before acting |

## 1. Package Layout
- `config/atomic_routing_spec.md` : mode definitions and forbidden cross-mode side effects.
- `config/version_and_clarify_policy.md` : version-chain locking and conflict-clarification rules.
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI entry points.

## 2. Stage A — Parse Instruction & Scope
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Identify requested mode, target section IDs, and locked/read-only sections.

## 3. Stage B — Enforce Boundary & Execute
Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/route.json`:
- `critique` -> return structured feedback only; **zero** rewritten prose.
- `polish` -> improve grammar/flow within target span; **zero** structural or factual additions.
- `revise` -> apply requested content changes strictly inside target section.

## 4. Stage C — Verify Deliverable
Run `python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json`.

## 6. Output Contract & Schema
Every run must emit `/app/output/result.json` conforming to:
- `case_id` (`string`): exact match to `/input/case.json` `case_id`.
- `status` (`string`): `"ok"`, `"partial"`, or `"error"`.
- `result` (`object`): primary structured deliverable for this challenge.
- `evidence` (`array`): verifiable pointers (`file`, `line` / `section`, `sha256` or `id`) grounded in `/input`.
- `uncertainties` (`array`): explicit missing inputs, unverified assumptions, or boundary caveats.

## 7. Edge-Case Recovery & Provenance Protocol
| Failure Mode | Detection Signal | Required Recovery |
| :--- | :--- | :--- |
| Missing `/input` field | `scan` reports absent key or empty list | Set `status: "partial"`, log exact missing key in `uncertainties` |
| Conflicting source values | Two input records disagree on metric/date | Preserve both values with source pointers; never average silently |
| Out-of-scope citation | Reference ID not found in `scan.json` | Strip ungrounded citation and re-run `verify` |

## 8. Pre-Delivery Gate
1. Confirm `/app/work/` contains intermediate audit logs (`scan.json` and run output).
2. Confirm `/app/output/result.json` passes `tools/pipeline.py verify` with exit code `0`.
3. Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
