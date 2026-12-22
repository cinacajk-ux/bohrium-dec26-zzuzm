# Five-Class Reproduction Root-Cause Taxonomy

1. `full_repro`: All target metrics fall within tolerance.
2. `partial_repro_minor_drift`: Subset of metrics within tolerance; remainder show minor numerical drift.
3. `non_repro_missing_data`: Required dataset split, checkpoint, or config is absent from `/input`.
4. `non_repro_env_mismatch`: Unpinned dependencies or missing seed causes non-trivial divergence.
5. `non_repro_code_bug`: Execution fails or produces invalid outputs despite complete data and env.
