# SUBMISSION.md — zzu-formula-math-reasoning (challenge-7c37626c)

## 好任务
公式解析与数学推理需将符号对齐回原文定义，验证 SI 量纲齐次性，并安全执行数值代入与极限检查。

## 好作品
采用规则引擎 + 量纲矢量代数器 `tools/pipeline.py`（`scan | run | verify`）：基于 `ast.parse` 安全解析公式并校验 `[M, L, T, I, Theta]` 量纲齐次性。

## 好效果
已在含量纲正确公式（`F = m * a`）与量纲错误公式（`E = m * v`）的合成案例上完成 E2E 实测。
