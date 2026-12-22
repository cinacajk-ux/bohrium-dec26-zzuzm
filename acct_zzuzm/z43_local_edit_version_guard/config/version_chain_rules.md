# Version chain rules (z43)

## Chain principle
Version k is produced **from version k-1**, never from the original again. The only thing that differs between the two is the requested change of round k.

## Writing the round contract
For each round keep two lists:
1. **Change** - object, property, new value ("make curve 2 dashed", "rename legend entry 'Ctrl' to 'Control'").
2. **Lock** - everything else, including the effects of all earlier rounds.

## Prompt template
"Edit the attached figure (version v{k-1}). Change ONLY: {change}. Keep every other element exactly as it is, including {locked list}. Keep canvas size {W}x{H}. Do not redraw the figure."

## Common traps
- Round 2 prompt forgets that round 1 changed the legend, so the legend is rewritten with the old text.
- "Make the figure cleaner" invites global restyling. Never use vague words.
- Using the original input as the base for every round produces versions that each contain only one edit instead of a cumulative history.

## Deliverables
Every requested version file, a ledger that lists round, change, edit box and diff numbers, and honest limitations.
