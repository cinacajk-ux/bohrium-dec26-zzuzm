# SUBMISSION.md — zzu-ai-context-judge (ai-53cb5f80)

## 好任务
确定性脚本圈出的疑似 AI 式表达常把正常学术结构（定义、方法顺序、证据边界）误判为问题。本任务要求在不改写原文、不扩大候选范围的前提下，逐项输出严格二元结论（`应修改`/`应保留`）及可回查依据。

## 好作品
采用规则引擎 + 原生 `.docx` XML 解析器 `tools/pipeline.py`（`scan | run | validate-judgments | verify`）：自动提取黄色高亮候选锚点与上下文，并用 `validate-judgments` 强制校验二元标签、候选覆盖率与零改写泄露。

## 好效果
已在含黄色高亮 `C01-1..C01-3` 的合成 `.docx` 上完成 E2E 实测，准确提取全部高亮片段并拦截非二元标签与缺失候选。
