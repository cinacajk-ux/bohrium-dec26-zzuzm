---
name: zzu-writing-boundary-switch
description: "Rule-engine and single-entry pipeline for 科研写作边界切换与受保护片段锁定 (challenge-7817b701) using declarative rules.yaml and deterministic verification."
---

# 科研写作边界切换与受保护片段锁定 (`zzu-writing-boundary-switch` / `challenge-7817b701`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **科研写作边界切换与受保护片段锁定** (`challenge-7817b701`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Lock equations, code/identifiers, verbatim quotes, and citation keys before editing
- Log exact boundary-switch rule IDs
- Prevent mode bleed

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/work/tool_output.json
```
**Output Mode (`work_draft`)**: Write diagnostics ONLY to `/app/work/tool_output.json` and author final visual/editorial deliverables directly in `/app/output/`.

## Stage 3: Edge Cases & Guardrails
- Inline math inside prose
- Nested quotation blocks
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
