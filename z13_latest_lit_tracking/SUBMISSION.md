# SUBMISSION.md — zzu-latest-lit-tracking (challenge-1e85736f)

## 好任务
Compute incremental diffs between `prior_state` and `new_batch`, classifying every record into `NEW_PUBLICATION`, `METADATA_UPDATED`, or `ALREADY_SEEN_DUPLICATE`.

## 好作品
采用类封装规则引擎 `tools/pipeline.py`（`scan | run | verify`）实现确定性核查。

## 好效果
已在合成案例上完成 E2E 实测通过。
