# SUBMISSION.md — zzu-sci-figure-interp (challenge-f35e4ca5)

## 好任务
科研图表解析常在“读错坐标轴/单位”、“漏掉误差线与显著性标记”、“混淆直接可读事实与推断”以及“对未提供原图的图注强行编造数值”四处失分。本 Skill 面向包含 1 张原始图与若干原始数据表的科研读图任务，强制以实际输入文件为唯一事实依据。

## 好作品
采用 `config/rules.yaml` + 两份领域规范手册 + 单入口 `tools/pipeline.py`（`scan | run | verify`）的规则引擎架构：`tools/pipeline.py` 使用 Pillow + NumPy 检测图像分辨率、墨迹边界框、坐标轴候选线与曲线色簇数量，完整解析 `.csv/.tsv` 表格并识别缺失原图的 `missing_visual_gaps`，配合三层证据标签（`图中直接可读`/`合理推断`/`无法确定`）完成可复核交付。

## 好效果
已在合成多曲线图 + 含误差线 CSV 表 + 缺失图注的 E2E 测试中实测通过：能准确识别图像曲线色簇、解析表格单位与误差项，并自动将未提供图片的 `Fig. 2` 标为 `missing_visual_gaps`（`无法确定`）。受限于无外部 OCR，复杂重叠图例仍需结合视觉读图复核。
