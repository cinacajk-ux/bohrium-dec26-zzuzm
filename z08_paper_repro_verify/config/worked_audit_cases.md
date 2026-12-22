# Worked Audit Cases & Regression Fixtures

## Case 1 — Complete Input Happy Path
- Input contains full metadata, deterministic identifiers, and consistent constraints.
- Expected `status`: `"ok"`, empty `uncertainties`, and `verify` exit code `0`.

## Case 2 — Partial Input with Missing Optional Fields
- Input omits secondary provenance or baseline split.
- Expected `status`: `"partial"`, explicit missing-field entry in `uncertainties`, zero fabricated values.

## Case 3 — Conflicting Records
- Two files in `/input` report different values for the same metric.
- Expected behavior: preserve both with file+line pointers and flag conflict in `uncertainties`.
