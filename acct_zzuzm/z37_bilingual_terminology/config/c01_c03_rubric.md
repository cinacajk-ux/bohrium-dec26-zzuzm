# C01-C03 rubric reading (z37)

The score rewards a term base that can be re-checked. Typical review questions and how this package answers them:

| Review question | Where it is answered |
| :--- | :--- |
| Is every confirmed pair traceable to a source, an excerpt and a locator? | `library.json` + `evidence.json`, rule T1 |
| Are doubtful items kept out of the confirmed table? | `pending-verification.json`, rule T2 |
| Were duplicates merged with a recorded reason? | `audit_issues.json` / `changes.json`, rule T3 |
| Does the maintenance run keep IDs and record before/after values? | `changes.json`, `stable_ids`, rule T4 |
| Does the run state honestly what was searched? | `offline_only`, `scope_note`, rule T5 |
| Can another person reuse the table (boundaries, schema)? | `usage_boundary`, `termbase_schema.md`, rule T6 |

## C01 specifics
Look for: two spellings of one concept, a pair whose Chinese rendering is doubtful, a row without source (old note), a row whose evidence points to another term. Output a revision rationale for every change.

## C02 specifics
No ready answers are given. Concepts come from the brief; wording comes from the excerpts. If a concept is not covered by any card, it belongs in the pending table, not in the library.

## C03 specifics
Six public requests cover: verifying one pair, merging duplicate forms, handling one paper that appears twice, checking a boundary value, trying a new term, explaining the effect of a missing full text. Every request needs a row in `changes.json`, even when the decision is "deferred".
