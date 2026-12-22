# SUBMISSION.md — zzu-paper-writing-from-mat (challenge-308a6fdc)

## 好任务
依据分散实验记录、表格与文献材料起草学术论文章节时，常出现“编造未报告数值”、“引用与论断错配”、“缺少必备声明”或“只给提纲不给可编辑正文”等问题。

## 好作品
采用规则引擎 + 单入口 `tools/pipeline.py`（`scan | run | audit-draft | verify`）：支持 `.docx` XML、`.csv/.tsv`、`.md/.bib` 的多格式事实与引文索引，并提供 `audit-draft` 自动核查成稿中的无据数字与孤立引文，缺失项统一显式标注 `[GAP]`。

## 好效果
已在合成 `.docx` + `.csv` + `.md` 材料与含故意错误数字/引文的草稿上完成 E2E 实测，成功检出 `ungrounded_numbers` 与 `orphan_citations`。
