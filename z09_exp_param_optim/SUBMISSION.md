# SUBMISSION.md — zzu-exp-param-optim (challenge-ec02b694)

## 好任务
实验参数优化需在有限参数域与前瞻性资源/预算/机时合同约束下，对 3 个候选版本做真实算术校验与排序。

## 好作品
采用规则引擎 + 单入口 `tools/pipeline.py`（`scan | run | verify`）：校验有限参数域成员关系与预算/机时算术，并对 3 个版本可行性排序。

## 好效果
已在含越界参数与超预算版本的 3 方案合成案例上完成 E2E 实测。
