# Verdict and Downgrade Guide (z11)

## Verdict derivation
1. No gate assessed -> `INSUFFICIENT_EVIDENCE`.
2. A hard blocker failed -> `NO_GO`.
3. Any risk/fail on a soft gate, or any gate left unassessed -> `CONDITIONAL_GO` with the conditions listed.
4. Every gate assessed and passing -> `GO`.

## Downgrade options by gate
- Budget: drop a replicate arm, use a lower reagent grade, or run a pilot first.
- Timeline: split into two phases and reserve the bottleneck instrument first.
- Power: raise n per group, or state the larger minimal detectable effect that the current n supports.
- Controls: add the missing control before any other work.
Each option must name the gate it repairs and the residual risk it leaves.
