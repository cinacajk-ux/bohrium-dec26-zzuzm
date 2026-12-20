# Arrow topology rules (z42)

## Reading the relation list
A relation is an ordered pair `(source, target)` with an optional label. The order matters: `A -> B` and `B -> A` are different scientific statements (for example *inhibits* versus *is inhibited by*). Copy the pair exactly from the case file.

## Anomalies the engine reports
| Finding | Meaning | Action |
| :--- | :--- | :--- |
| `self_loops` | an edge from a node to itself | keep if the case demands it (feedback), otherwise ask whether it is a data error; mention in `limitations` |
| `duplicate_edges` | same pair listed twice | draw it once, note the duplicate |
| `bidirectional_pairs` | both `A -> B` and `B -> A` exist | draw two clearly separated arrows, or one double-headed arrow only if the case says so |
| `orphan_nodes` | node with no edge | still draw it, label unchanged |
| `unknown_endpoints` | an edge refers to an undeclared node | add the node with the label from the edge list and flag it |
| `nodes_in_cycles` | layering impossible for these nodes | place them manually in the earliest layer of the cycle and route the back edge around |

## Layering
Layer 0 contains nodes with no incoming edge. Every other node sits one layer after its deepest predecessor. For portrait output the layers become rows from top to bottom; for landscape they become columns from left to right. This keeps most arrows flowing in one direction and reduces crossings.

## Checklist before calling the model
1. Edge table complete and in the case order.
2. Node labels copied verbatim.
3. Orientation chosen (case first, otherwise the engine recommendation).
4. Anomalies understood and noted.
