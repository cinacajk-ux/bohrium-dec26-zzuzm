# Citation Matching Rules (z32)

1. Split the text at the line `References` / `Bibliography` / `参考文献`.
2. Numeric keys: `[n]`, `[a, b]`, `[a-b]` (en dash accepted).
3. Author-year keys: `Smith (2020)`, `(Smith et al., 2020)`, `(Smith and Lee, 2020)`.
4. Reference entries: `[n] text`, `n. text`, or a line starting with an author and containing a year.
5. Compare first-author surnames case-insensitively; years must be equal.
Never repair a mismatch silently: report it with both values.

## Parsing notes
The reference block begins at the last `References` heading. Lines are read one per entry; wrapped entries should be joined before matching. Names with particles (`van der Waals`) are matched on the first capitalised token only, which is a known limitation to disclose.
When a paper cites by DOI only, record the DOI as the key and say the author-year matcher was not applicable.
Verify that every numbered citation in tables, figure captions, and supplementary callouts is also included in the in-text citation set before flagging any reference as uncited.
