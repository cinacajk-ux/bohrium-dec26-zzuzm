# Deterministic Classification & Canonical Naming Grammar

## 1. Category Routing Priority
1. `01_papers/` : peer-reviewed articles, preprints, technical reports.
2. `02_datasets/` : `.csv`, `.parquet`, `.jsonl`, `.xlsx` data tables.
3. `03_code_configs/` : `.py`, `.yaml`, `.json`, `.sh` scripts and manifests.
4. `04_notes_slides/` : `.md`, `.txt`, `.pptx` summaries and slide decks.
5. `99_unclassified/` : corrupted or ambiguous files pending human triage.

## 2. Canonical Filename Grammar
Format: `<YYYY>_<AuthorOrSource>_<ShortSlug>[_v<N>].<ext>`
- Replace spaces/punctuation with `_`; collapse repeated underscores.
- Preserve original extension in lowercase.
- Never overwrite an existing target path; increment `_v2`, `_v3` deterministically.
