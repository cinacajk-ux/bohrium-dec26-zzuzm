---
name: zzu-source-linked-qa
description: "Rule-engine and single-entry pipeline for 科研资料库溯源问答 (challenge-80dd5ddc) using declarative rules.yaml and deterministic verification."
---

# 科研资料库溯源问答 (`zzu-source-linked-qa` / `challenge-80dd5ddc`)

## Role & Scope
This skill implements a **Rule-Engine + Single-Entry Pipeline** (`config/rules.yaml` + `tools/pipeline.py`) for **科研资料库溯源问答** (`challenge-80dd5ddc`).
It is designed to deliver verifiable, contract-exact outputs grounded strictly in `/input` materials.

## Stage 1: Workspace Scan & Contract Discovery
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan_manifest.json`.
2. Inspect `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `common/output-requirements.md` if present.
3. Read `config/rules.yaml` for domain invariants and anti-fabrication guardrails.

## Stage 2: Domain Rules & Execution
- Answer strictly from local library chunks with inline [doc_id#chunk_id] citations
- Attach verbatim supporting quote
- Return insufficient_evidence when unsupported

Run the single-entry pipeline:
```bash
python3 tools/pipeline.py run --input-dir /input --out /app/output/result.json
```
**Output Mode (`direct_output`)**: Write structured domain output to `/app/output/result.json` (plus any required CSV/SVG/JSON artifacts), then enrich with full reasoning.

## Stage 3: Edge Cases & Guardrails
- Multi-hop questions requiring 2+ chunks
- Adversarial questions outside library scope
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
