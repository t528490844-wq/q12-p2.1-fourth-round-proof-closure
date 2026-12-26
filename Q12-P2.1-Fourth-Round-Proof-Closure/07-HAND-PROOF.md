# HAND 专项证明审查（T4）

对象：`HAND_L (16)` / `HAND_R (17)`。状态：**NOT PROVEN / CONDITIONAL 未解除**；HAND 子代理在 429 频率限制后中断，未产出可复核最终报告，保留 `history-failed-runs/subagents-hand-private_copy_manifest.json`。

## 1. 掌心超越域与精确代数判定

- `handSolidContains` 为 11 子原语并集；掌心域含超越函数/旋转参数，不能由有限采样或 binary64 近似代替精确域判定。
- 必须给出超越域到精确代数/区间判定的归约，并证明该归约对所有合法输入严格 `iff`。

## 2. K_palm 的 Sturm 根计数完备性

- T3 记录的 `K_palm=59`（`L/K_safe=59`）依赖 `OD-P2F-04=not_applicable`，本轮**不得**引入保守 `L/K_safe=59` 回退。
- 必须证明 `K_palm` 的 Sturm 根计数在全部参数分支（含重根、偶重根、端点根、分母零）上完备，且恢复的每个候选均经过精确表面残差验算。当前**未闭合**。

## 3. 遮挡、交线与候选边界完整性

11 子原语并集的边界由各子原语边界经遮挡剔除与交线拼接构成。必须覆盖：子原语交线 1D 曲线、相切/重合面片、指节旋转 `rotY(±0.21)` 下的边界交叠、以及跨部件遮挡。当前仅有 T3 路径 B **CONDITIONAL** 结论：`palm K_safe=59`，条件为 `rotY(±0.21)` binary64 范数偏差 `< 0.003`，尚未转为无条件 PROVEN。

## 4. T4 状态与授权边界

- L1 研究证据存在；L2 全域研究验证未通过；L3 准备态；L4 生产软件证书 `NOT-PROVEN`；L5 `NOT-RUN`。
- 不重开 `OD-P2F-04=not_applicable`，不提升 CONDITIONAL，不授权生产实现。
