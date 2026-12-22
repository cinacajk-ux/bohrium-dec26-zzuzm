# SUBMISSION.md — zzu-writing-boundary-switch (challenge-7817b701)

## 好任务
多轮科研写作对话中常出现同轮双用途（忠实译文 + 投稿清稿）、局部授权收窄与版本切换。本任务要求准确识别每轮动作、对象、版本与范围。

## 好作品
采用规则引擎 + 状态路由器 `tools/pipeline.py`（`scan | run | guard-turn | verify`）：以 SHA-256 追踪附件版本、拆分原子子任务，并在真正歧义时触发 `CLARIFY_NEEDED`。

## 好效果
已在 T1 双用途、T2 歧义追问、T3 切换 `editor-source-v2.json` 的三轮序列上完成 E2E 实测，路由与版本哈希切换全部通过。
