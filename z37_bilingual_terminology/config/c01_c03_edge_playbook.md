# C01–C03 Bilingual Terminology Edge-Case Playbook (z37)

## C01: Existing Library Audit
- Deduplicate normalized forms (`micro-pore` vs `micropore`).
- Route any unsourced old note or doubtful EN-ZH pair to `pending_verification` with exact missing-evidence reason.

## C02: New Library from Brief (6 Topics)
- Every confirmed row requires: `term_id`, `en`, `zh`, `source_id`, `verbatim_excerpt`, `locator`, `usage_boundary`.
- Explicitly state: built offline from provided local source cards; no external web search performed.

## C03: Six Maintenance Requests
1. Verify pore-volume pair against source card.
2. Merge duplicate word forms while keeping `status: merged` and `merged_into` (never delete or reuse IDs).
3. Disambiguate two distinct entries cited from the same paper.
4. Enforce IUPAC pore-width boundaries: `< 2 nm` (micropore), `2–50 nm` (mesopore), `> 50 nm` (macropore).
5. Triage new hysteresis-loop term (`pending` if full text needed).
6. Disclose impact of missing full text honestly.
