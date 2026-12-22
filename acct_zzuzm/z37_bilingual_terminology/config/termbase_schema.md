# Termbase schema (z37)

## library entry
| Field | Meaning |
| :--- | :--- |
| `id` | stable identifier, never reused |
| `en`, `zh` | the bilingual pair as used in the source |
| `domain` | sub-field, for example `materials_electrochem` |
| `source_id` | key into `sources.json` |
| `definition` | short meaning in your own words (not a long quotation) |
| `usage_boundary` | where the term is valid; mention classifications and limits |
| `status` | `confirmed_in_source`, `pending_verification`, `merged` |
| `merged_into` | target id when merged |

## evidence entry
`term_id`, `source_id`, `quote` (short excerpt), `locator` (section, page or table). Excerpts stay short; copyright of the full text belongs to the rights holder.

## pending entry
`id`, `en`, `zh` (may be empty), `status: pending_verification`, `reason`, `required_evidence`.

## change entry
`request_id`, `action` (`update`, `merge`, `add`, `defer_to_pending`), `term_id`, `before`, `after`, `merged_into`, `rationale`.

## result.json
`case_id`, `challenge_id`, `status`, `case_mode`, `offline_only`, counts, list of written files, scope note, limitations.
