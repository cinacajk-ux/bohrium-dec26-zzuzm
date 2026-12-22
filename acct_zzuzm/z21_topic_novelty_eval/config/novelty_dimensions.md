# Five-Axis Novelty Decomposition & Scoring Rubric

## 1. Axis Definitions
| Axis | High Novelty (3) | Incremental (2) | Derivative / Overlap (1) |
| :--- | :--- | :--- | :--- |
| Problem | New formulation or previously unmodeled constraint | New domain transfer of known formulation | Identical task & metric to prior work |
| Mechanism | New mathematical/algorithmic principle | Non-trivial combination of known modules | Hyperparameter or prompt tweak only |
| Regime / Data | New modality, scale, or physical boundary | Extended dataset split or resolution | Same benchmark without new regime |
| Theory | New proof, bound, or conservation law | Tightened constant on known proof | No theoretical contribution claimed |
| Empirical | Clear gain over strong baselines + ablations | Mixed or narrow margin over baselines | Missing ablation or weak baseline |

## 2. Composite Verdict
- **Breakthrough / High**: >= 2 axes at `3` and zero axes with `direct_duplicate` overlap.
- **Moderate / Incremental**: Majority `2`, clear engineering or domain-transfer value.
- **Low / Saturated**: Direct overlap with >= 1 prior work in `/input` on both Problem and Mechanism.
