# SUBMISSION.md — zzu-ai-faithful-rewrite (ai-e194e609)

## 好任务
学术稿件保真改写要求仅修改圈定段落 `E01`–`E08`，在消除 AI 套话的同时 100% 保住数字、引文落点与“拟验证/已完成”研究状态。

## 好作品
采用规则引擎 + 原生 `.docx` XML 解析器 `tools/pipeline.py`（`scan | run | audit-rewrite | verify`）：自动构建每段锁定账本，并用 `audit-rewrite` 拦截丢数、丢引文与状态拔高。

## 好效果
已在含 `E01`–`E02`、`14.2%`、`(Li et al., 2024)` 与 `拟验证` 标记的合成 `.docx` 上实测通过，成功检出丢数与状态拔高。
