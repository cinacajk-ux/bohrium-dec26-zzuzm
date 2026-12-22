# IPC/CPC Taxonomy & Patent-Family Deduplication

## 1. IPC/CPC Code Normalization
- Extract standard codes matching `[A-H]\d{2}[A-Z]\s*\d+/\d+` (e.g., `G06F 16/33`, `H01M 10/0525`).
- Normalize whitespace before grouping so `G06F16/33` and `G06F 16/33` map to the same technology bucket.

## 2. Family Grouping & Priority Timeline
- Group filings by `family_id` or `priority_id`.
- Sort each family chronologically by `priority_date` to establish earliest-known prior art.
- Never fabricate patent publication numbers absent from `/input`.
