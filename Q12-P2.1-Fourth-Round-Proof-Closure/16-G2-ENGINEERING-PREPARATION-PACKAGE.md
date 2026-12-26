# G2 工程实施准备包（T4，仅准备、不授权实施）

对应任务 §十二 14 项内容；**不修改任何生产代码、Schema、校验器、样例或冻结 r1.2 基线**。

## 1. 数学证明到未来软件模块的映射

| 未来模块 | 数学来源 | T4 状态 | 授权需求 |
|---|---|---|---|
| `q12/partExactSdf` 及 18 部件精确 SDF 内核 | `02/03/04..09` 各部件证明与 DAG | 仅 HEAD 次数界与 TORSO 缺陷案例级闭环；全域未闭合 | G1 + D-20 + GPT 审查 + Owner 签署 |
| `q12/compareBoundaryDistanceToDelta` | 严格 `iff` 统一规格（`near ⇔ d_P(p)≤δ`） | 研究层案例级；生产未实现 | 同上 |
| `q12/nearBoundaryMaskExactAt` | 边界精确成员判据 | 生产未实现 | 同上 |
| `q12/ruleVersion.js`（仅验证路径） | 规则版本一致性 | 白名单不变，`q12/hash.js` 永不改 | G1 规格锁签批 |

## 2. 18 部件精确 SDF 接口规格（拟议，未授权）

- 输入：`partId ∈ 1..18`；`x,y,z` 为有限 JS number，按精确 binary64 dyadic 有理解释；`δ>0` 为有限 binary64；`rule_version.id = q12-r12-580b327dce6321feb979bef2`。
- 输出：`cmp = sign_exact(d_P(p) - δ) ∈ {-1,0,+1}`、`distance_sign ∈ {-1(内),0(边界),+1(外)}`、`boundary_distance_sq`（无符号距离平方，精确有理语义）、`proof_kind`、`near_bit = [cmp ≤ 0]`。
- 边界 `p∈∂Ω, δ>0` ⇒ `cmp=-1, near=true`（不得写成 `cmp=0`）。
- 精确等号 `d=δ` ⇒ `cmp=0` **仅在精确等号被证明时**；否则 `UNRESOLVED`，禁止 epsilon/容差把 `d=δ+2^-70` 误判 near。

## 3. 严格比较器语义

固定 `validateRuleVersion` 通过；`TV-NEAR-01/02` 的 `near_boundary=false` 不变；`member` / `mask_unchanged` 既有期望不变；运行器从批准基线 JSON 读期望，不硬编码；`OD-P2F-04=not_applicable`（禁保守 `L/K_safe=59`）；`OD-P2F-05=A0`。

## 4. 退化与异常处理契约

非有限坐标 `E_INVALID_COORD`；非法 `partId` `E_INVALID_PART_ID`；非有限或 `δ≤0` `E_INVALID_GEOMETRY`；内部不变量违例或候选/预算/分母零未证明 `E_NEAR_SDF_INVARIANT_VIOLATION`（拟议新错误码，需授权）并 **fail-closed**，绝不 catch 后默认 `near=false`。禁止 `AssertionError` 与静默 `continue` 充当判定。

## 5. 输入输出及数据结构

遵循 `q12-part-exact-sdf-certificate/v1` 与统一比较器 Schema（`additionalProperties=false`，20 个负向变异全被拒——见真实沙箱实验 `unified_comparator_experiments`）；P3-B 形态② 与 3-key 简写对象被拒绝。

## 6. 软件证书义务映射

见 `10-144-OBLIGATION-MATRIX.md` / `.json`（144 子集 + 完整 216 映射，15 必填字段，五状态分离，L4=0/L5=0）。

## 7. 测试向量与反例库

- 42 向量冻结基线：`b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf`（只读，不重制）。
- `13-counterexamples-and-boundary-suite/`：TORSO 8 缺陷案例、tie/邻域、非光滑结点精确 tie 引理；`R-CMP-ROUND-01`（`d_exact=δ_f64+2^-70` 时 naive fl 误判）；`D-H-SYM` 对称面半轴颠倒反例；20 个 Schema 负向变异。

## 8. 性能风险与复杂度分析

- HEAD 统一上界 36（Piece I 紧 36、Piece II 6）⇒ 每候选 Sturm 隔离在 36 次多项式上；精确有理系数位数随 Sylvester 展开增长， Piece I 最高项系数分母约 42 位十进制。
- TORSO 纯区间 B&B 在**非光滑 R 局部极小结点**存在 `Θ(1/h)` 慢收敛（实测 `T4_torso_crosscheck_v3` 30000 splits 仍 `lb<δ²`）；需以闭式 stationarity 引理（L1–L7 型）替代纯细分，不可靠增大预算或 epsilon 掩盖。
- `D-15 256MB/2s` 资源预算仍 **PENDING**，不得当作已达指标。

## 9. 资源预算及测量方案

对每部件记录 `wall_duration_s`、`splits`、`heap_size`、最大有理分子/分母位数、峰值内存；在隔离环境固定 `PYTHONHASHSEED=20261226`，输入 SHA 前后双核验；预算耗尽必须 `UNRESOLVED` 并记录实测数字，不得改写为 PASS。

## 10. 模块依赖图

`03-COMPLETE-PROOF-DEPENDENCY-GRAPH.md` / `.json`：18 部件 `part_id → 定义 → 引理 → 主定理 → 算法 → 证据 → 独立复核结果`；跨部件组合依赖见 `09-CROSS-PART-COMPOSITION-PROOF.md`。

## 11. 实施顺序建议（仅建议，未授权）

G0 裁定 OD 与 G1 规格锁 → G1 精确比较器与错误码（先简单 12 部件）→ G2 HEAD/Piece II 分段紧度 → G3 TORSO 闭式 stationarity 推广 → G4 CLAV/HAND 构造性候选与跨部件组合 → G5 正式测试与新基线（须单独授权）。

## 12. 回滚与故障隔离

冻结 r1.2 ZIP 与 42 向量为唯一只读回滚锚点；生产改动按文件白名单逐文件 SHA-256 快照；任何 `UNRESOLVED`/不变量违例立即 fail-closed 并回滚到已批准版本；研究代码仅在独立目录运行。

## 13. 生产文件白名单与禁止修改清单

白名单候选（**均未授权改动**）：Phase 1 四模块中除 `q12/hash.js` 外的 `ruleVersion.js / regions.js / denseGrid.js`（且需 G1+D-20 与基线重制授权）、拟议新精确 SDF/比较器接口。**永不修改**：`q12/hash.js`、r1.2 冻结包、42 向量、已批准 Schema/校验器/样例、S1.6、P2-2/P3/P5。

## 14. 尚未获得授权的变更列表

18 部件生产精确 SDF 内核、3 个拟议接口与错误码、任何生产基线/Schema 变更、新基线重制、正式测试扩展、PENDING 阈值提升、G-P2F-PROOF 签批与 G2 实施授权——**全部为授权阻断，本包不执行任何一项**。
