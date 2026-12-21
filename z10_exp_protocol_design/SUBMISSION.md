# SUBMISSION.md — zzu-exp-protocol-design (challenge-cf1995b5)

## 好任务
实验方案生成与优化需核查 3 个候选版本的对照完整性、步骤依赖有向无环图（DAG）以及预算/工时算术。

## 好作品
采用规则引擎 + 拓扑排序核查器 `tools/pipeline.py`（`scan | run | verify`）：自动检测缺失对照、步骤循环依赖与预算超限。

## 好效果
已在含缺阴性对照与循环依赖的 3 版本合成方案上完成 E2E 实测。
