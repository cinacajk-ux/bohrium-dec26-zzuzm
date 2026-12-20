---
name: zzu-paper-writing-from-mat
description: "Rule-engine and single-entry pipeline for 基于科研材料的IMRaD论文起草 (challenge-308a6fdc) using declarative rules.yaml and deterministic verification."
---

# 基于科研材料的IMRaD论文起草 (`zzu-paper-writing-from-mat` / `challenge-308a6fdc`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **基于科研材料的IMRaD论文起草** (`challenge-308a6fdc`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Cross-check every number, table, and figure in draft against raw /input materials
- Maintain strict IMRaD section boundaries
- Never invent citations or statistics

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
**Output Mode (`work_draft`)**: Write diagnostics ONLY to `/app/work/tool_output.json` and author final visual/editorial deliverables directly in `/app/output/`.

## Stage 3: Edge Cases & Guardrails
- Incomplete experimental results marked as gaps
- Conflicting draft notes
- Never fabricate numbers, citations, DOIs, or unverified file paths.
- Preserve exact `case_id` and disclose limitations honestly when evidence is incomplete.

## Stage 4: Pre-Delivery Contract Gate
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify_report.json
```
Confirm `"passed": true` and all required auxiliary artifacts exist before finishing.

## Domain Playbook & Native Office/SQLite Inspection
- Read `config/domain_playbook.md` before executing.
- For `.docx` / `.xlsx` / `.sqlite` inputs, inspect actual document paragraphs, sheets, and table schemas rather than relying on filenames.
- For `cases/C0X/input.json` + `common/output-requirements.md`, satisfy every case-level and common output requirement.
- **Pre-Delivery Rubric Check**: Verify 100% `output_contract` completeness, zero fabricated values/citations, and explicit limitation disclosure.
