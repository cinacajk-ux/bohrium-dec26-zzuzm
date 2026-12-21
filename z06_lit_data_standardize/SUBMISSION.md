# SUBMISSION.md — zzu-lit-data-standardize (challenge-f4bca185)

## 好任务
文献抽取数据标准化需在统一单位与合并重复抽取的同时，绝不把不同实验条件错并，也绝不猜未知单位。

## 好作品
采用规则引擎 + 单入口 `tools/pipeline.py`（`scan | run | verify`）：以 `(paper_id, condition, metric)` 为去重键保护不同条件，保留 `raw_value`/`raw_unit`，并将未知单位隔离至 `unknown_unit_queue`。

## 好效果
已在含同条件重复、不同温度条件与未知单位的合成文献抽取 CSV 上完成 E2E 实测。
