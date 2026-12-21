# SUBMISSION.md — zzu-exp-anomaly-interp (challenge-8354c69a)

## 好任务
实验异常现象解释需从原始多表单工作簿（`.xlsx`/`.csv`）中准确定位异常点，并将“观测异常”与“机制假说”、“待湿实验确认”严格分层，绝不编造实验原因。

## 好作品
采用规则引擎 + 原生多表单 `.xlsx` XML 解析器 `tools/pipeline.py`（`scan | run | verify`）：使用 Modified Z-score (MAD) 定位异常点并强制三层认知分层。

## 好效果
已在合成多表单 `.xlsx` 含 10-sigma 离群值案例上完成 E2E 实测，准确检出 `observed_data_anomaly`。
