# SUBMISSION.md — zzu-paper-repro-verify (challenge-da62e8d4)

## 好任务
论文复现与方法验证要求实际运行包内候选数值脚本，按事前容差比对基准指标，并对差异做可核验归因。

## 好作品
采用规则引擎 + 真实子进程复现器 `tools/pipeline.py`（`scan | run | verify`）：记录真实 Python/OS 环境、执行全部候选脚本并按 `abs_tol` 判定通过与否。

## 好效果
已在含双候选脚本（`method_a.py` 达标、`method_b.py` 超容差）的合成复现案例上完成 E2E 实测。
