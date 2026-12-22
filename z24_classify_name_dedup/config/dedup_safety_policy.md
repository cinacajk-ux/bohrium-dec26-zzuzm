# Exact Deduplication vs Near-Duplicate Quarantine

## 1. Two-Tier Dedup Policy
- **Tier 1 (Exact SHA-256 Match)**: Byte-identical files. Retain the copy with the cleanest metadata/shortest path; record all other copies as `exact_duplicate` pointing to `canonical_path`.
- **Tier 2 (Near-Duplicate)**: Matching DOI or normalized title similarity `>= 0.85`, but different SHA-256 (e.g., preprint vs camera-ready, annotated vs clean PDF). **Prohibited from deletion** — place in `quarantine_review` with side-by-side size and hash metadata.

## 2. Reversible Manifest
Every rename or dedup action emits `{ "action", "src", "dst", "sha256", "reason" }` so any batch can be rolled back 1:1.
