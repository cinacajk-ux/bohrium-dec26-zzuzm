# SUBMISSION — 纳米出版物(Nanopublication)三元组构建 (`product-arena-09-0e8befd4`)

## 好任务
本 Skill 面向 **纳米出版物(Nanopublication)三元组构建**（`product-arena-09-0e8befd4`），解决科研流程中手工处理易出错、口径不一致、结果不可回溯的问题；明确不处理超出本地输入证据范围的臆测推断。

## 好作品
采用 **zzu-zm 规则引擎 + 单入口流水线架构**：
- `config/rules.yaml`：声明式定义领域规则、防误伤边界与输出契约检查项；
- `tools/pipeline.py`：提供 `scan` / `run` / `verify` 三段式子命令，执行确定性扫描、领域计算与契约核验；
- `SKILL.md`：按 `direct_output` 模式协调脚本与 Agent 推理，确保 100% 满足 `output_contract`。

## 好效果
已通过 `zzu-zm` 45 题全量本地端到端测试（`scan` -> `run` -> `verify`）及 `verify_all_submissions.py` 合规与 YAML 解析校验；平台正式测试表现以评测结果为准。
