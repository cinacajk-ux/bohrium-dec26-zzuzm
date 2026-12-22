# Prior-Art Overlap Classification & Corpus Boundary

## 1. Overlap Categories
- `direct_duplicate`: Same problem, same core mechanism, same regime.
- `incremental_extension`: Same core mechanism with new loss term, dataset, or scale.
- `orthogonal_complement`: Solves a related bottleneck via a distinct mechanism.
- `contradicting_evidence`: Prior work reports negative results or infeasibility for the claimed direction.

## 2. Closed-Corpus Provenance
Every comparison row in `result.json` must bind to a `doc_id` or filename present in `/app/work/scan.json`. External memory citations are prohibited; missing literature coverage is reported explicitly in `uncertainties`.
