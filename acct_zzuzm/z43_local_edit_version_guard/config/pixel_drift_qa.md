# Pixel drift QA (z43)

## What is measured
`diff-versions` compares two same-size RGB images. A pixel counts as changed when any channel differs by more than 24 levels. The edit boxes mark where change is allowed.
- `outside_changed_pct` : percent of pixels outside the boxes that changed. Above 2.5 means drift.
- `inside_changed_pct` : percent of pixels inside the boxes that changed. Below 0.5 means the edit probably did not happen.
- `mean_abs_diff_outside` : average absolute difference outside the boxes; small values with a high percentage indicate faint re-rendering noise.
- `size_changed` : canvas differs; always a failure for a local edit.

## Choosing the boxes
Use the smallest rectangle that contains the edited object plus 8-16 px. Several edits in one round need several boxes. A box that is too large hides drift; too small produces false alarms near the edge.

## Reacting
| Report | Reaction |
| :--- | :--- |
| drift true, edit true | regenerate; make the lock sentence more specific; reduce the edit target |
| drift false, edit false | instruction was ignored; rewrite it naming object/property/value |
| drift true, edit false | model redrew everything but did not make the change; start again from v(k-1) |
| both fine | still look at the picture and confirm the changed text or style |

## Reporting
Copy the four numbers into the change ledger of `result.json`. If the final accepted version still has slight drift, state the percentage.
