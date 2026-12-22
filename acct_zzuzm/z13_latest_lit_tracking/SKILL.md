---
name: zzu-latest-lit-tracking
description: "Rule-engine workflow for incremental literature snapshot diffing (challenge-1e85736f): DOI/arXiv/title normalization, preprint-to-published transitions, retraction alerts, and UTC window backfill."
---

# 最新文献发现与追踪 (`zzu-latest-lit-tracking` / `challenge-1e85736f`)

## 0. What this skill is for
Tracking incremental literature batches fails in four ways: emitting duplicate alerts when an `arXiv:2401.0001v1` preprint is promoted to `v2` or a journal DOI, missing delayed-indexing backfills (`published_date < window.start <= indexed_date`), burying retraction/erratum notices, and claiming live web recall over a finite local snapshot.

## 1. Files in this package
- `tools/pipeline.py` : `scan`, `run`, `verify` CLI with DOI/arXiv/title normalization and SHA-256 `idempotent_replay_hash`.
- `config/rules.yaml` : finite-snapshot bounds and version-chain rules.
- `config/domain_playbook.md` : incremental diffing, backfill, and retraction protocol.
- `config/contract_and_provenance.md` : output contract (`new_items`, `updated_items`, `suppressed_duplicates`, `retractions_or_corrections`, `window_audit`).

## 2. Stage A — Snapshot Discovery & Diffing
1. Run `python3 tools/pipeline.py scan --input-dir /input --out /app/work/scan.json`.
2. Run `python3 tools/pipeline.py run --input-dir /input --out /app/work/diag.json` to compare `previous_snapshot` vs `current_snapshot` (or `prior_state` vs `new_batch`).

## 3. Stage B — Five Core Rules
**R1 Normalize identifiers.** Canonicalize `doi` (lowercase, stripped URL prefix), `arxiv_id` (strip `vN` suffix), and normalized title before diffing.
**R2 Track promotions in `updated_items`.** A `preprint -> published` transition updates an existing record rather than creating a brand-new alert.
**R3 Surface retractions.** Flag `retracted`, `erratum`, `correction`, or `withdrawn` notices in `retractions_or_corrections`.
**R4 Backfill without duplicate alerts.** Capture `published_date < window.start <= indexed_date` in `window_audit.delayed_indexing_backfills` and emit `idempotent_replay_hash`.
**R5 Finite-snapshot honesty.** Never claim live remote crawling or global recall.

## 4. Stage C — Deliver & Verify
Write `/app/output/result.json` with exact `case_id`, `status`, `new_items`, `updated_items`, `suppressed_duplicates`, `retractions_or_corrections`, `window_audit`, `evidence`, and `uncertainties`, then run:
```bash
python3 tools/pipeline.py verify --case-json /input/case.json --result-json /app/output/result.json --out /app/work/verify.json
```

## 5. Checklist Before Finishing
- [ ] `tools/pipeline.py run` executed and `idempotent_replay_hash` recorded
- [ ] Preprint-to-published promotions routed to `updated_items`
- [ ] Retractions/errata surfaced in `retractions_or_corrections`
- [ ] `verify` returned `passed: true`
