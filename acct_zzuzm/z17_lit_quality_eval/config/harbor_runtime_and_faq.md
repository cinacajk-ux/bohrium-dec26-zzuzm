# Harbor Runtime Contract & Reviewer FAQ

## 1. Execution Environment & Paths
- **Skill Mount**: `/skills/weekly-skill` (read-only)
- **Input Directory**: `/input` (`case.json`, `task.md`, and corpus/patent/workorder files)
- **Work Directory**: `/app/work/` (intermediate diagnostics, manifests, and verification logs)
- **Output Directory**: `/app/output/result.json` (final structured deliverable)
- **Budget**: 64 model requests, 900 seconds, 16,384 tokens per response; <= 50 UTF-8 text files, <= 500 KB each, <= 2 MB total.

## 2. Frequently Asked Questions
**Q1: Why must we never claim global recall or live database coverage?**
Because the evaluation harness runs offline over a finite snapshot of supplied documents. Claiming live API coverage or unverified recall violates the honesty contract.

**Q2: How should duplicate records from Crossref and EuropePMC be handled?**
Merge by normalized DOI or title, increment `dedup_count`, and preserve every database name in `source_provenance`.

**Q3: What if a paper omits blinding or randomization details?**
Mark the corresponding Risk-of-Bias domain as `not_reported`—never `low`.

**Q4: What if two documents in multi-document comparison use different units or target pollutants?**
Mark `comparable: false`, list `units` and `pollutant` in `mismatch_axes`, and do not pool their quantitative values.
