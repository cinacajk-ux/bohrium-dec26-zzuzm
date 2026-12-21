# SUBMISSION.md — zzu-discussion-hedge-prevent (challenge-b54a152b)

## 好任务
从研究记录与提纲起草讨论初稿时，常把提纲里的“待核实问题”误写成研究既定缺陷，或夹带无据退让与冗余来源表。

## 好作品
采用规则引擎 + 单入口 `tools/pipeline.py`（`scan | run | check-draft | verify`）：将提纲分流为四类桶，并用 `check-draft` 拦截字数超限、正文泄露来源表以及把待核实问题写成缺陷的错误。

## 好效果
已在含待核实提纲项与字数预算 `[80, 140]` 的合成案例上完成 E2E 实测，成功拦截泄露表格与字数超限。
