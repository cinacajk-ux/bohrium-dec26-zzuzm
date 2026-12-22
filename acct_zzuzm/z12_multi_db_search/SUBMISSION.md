# SUBMISSION.md — zzu-multi-db-search (challenge-5c918ff0)

## 好任务
Normalize Crossref/EuropePMC/publisher records into a unified schema, deduplicate by DOI + normalized title while retaining all `source_provenance` tags, and report finite-snapshot coverage.

## 好作品
采用类封装规则引擎 `tools/pipeline.py`（`scan | run | verify`）实现确定性核查。

## 好效果
已在合成案例上完成 E2E 实测通过。
