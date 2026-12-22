# Re-flow prompt cookbook (z42)

## Base prompt (portrait)
"Re-layout this scientific diagram as a portrait figure. Keep every node label exactly as listed. Place nodes in horizontal tiers from top to bottom following the dependency order. Draw only the listed arrows, arrowhead at the target. Do not reverse arrows, do not add arrows, do not overlap labels or boxes, keep at least 12 px of white space around text. White background."

## Base prompt (landscape)
Same text with "landscape ... in vertical columns from left to right".

## Correction prompts after a failed QA round
- Reversed arrow: "Arrow E3 must start at node B and end at node C with the arrowhead at C. Currently it is reversed. Fix only this arrow; keep every other arrow, node and label unchanged."
- Missing node: "The node 'X' is missing. Add it as a box in tier 2 with the same style as the other boxes; keep all other elements unchanged."
- Colliding labels: "The labels of E2 and E5 overlap. Move the label of E5 slightly to the right of its arrow; do not move any box."
- Crowding: "Increase vertical spacing between tiers by about 30 percent and wrap long labels onto two lines."

## Things to avoid
- Telling the model to "improve the design": it will restyle and drop content.
- Re-sending the whole prompt without the already satisfied edges: they may regress.
- Accepting a picture without ticking each `E<k>`.

## Result log example
`E1 ok, E2 ok, E3 fixed in round 2, E4 ok; layout portrait 1200x1800; remaining limitation: none`.
