# 18/18 部件全量数学证明审查（T4）

任务：`Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05`。
严格红线：P2-1 路线 18 部件全部精确 SDF、严格 `near ⇔ d_P(p) ≤ δ`、禁止 epsilon/容差吞并/未证 tie/保守回退；保留 binary64 精确 dyadic 解释。

## 1. 逐部件状态总表

| part_id | 名称 | 定义摘要 | T4 状态 | 独立复核结果 |
|---|---|---|---|---|
| 1 | HEAD | HEAD: 两段 J(v) 变半径椭球 (Piece I v∈[-1,1/4], Piece II v∈[1/4,1]) | NOT PASS (研究次数界复算通过；全域精确边界未闭合) | INDEPENDENTLY RECOMPUTED (degree bound & Yun/root counts); full-domain boundary QE NOT PROVEN |
| 2 | NECK | R-DEC 精确椭球闭域；坐标按 binary64 dyadic 有理解释，δ>0 有限 binary64 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 3 | CLAV | CLAV: 两个圆台/胶囊交并遮挡域及 I₀ 与公共端盖圆盘 | NOT PASS | NOT RUN (T4 子代理 429 中断；沿用 T3 缺口) |
| 4 | DELT_L | R-DEC 精确圆台/胶囊原语闭域；part_id=4 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 5 | DELT_R | R-DEC 精确圆台/胶囊原语闭域；part_id=5 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 6 | TORSO_SHELL | TORSO_SHELL: Ω_6={-3/10≤y≤1/2, rho≤1, y≤T(x), rho≥93/100} | NOT PASS (缺陷根因闭环；全域构造性证书未完成) | 15/15 CROSS-VERIFIED + KNOT-TIE EXACT LEMMA; FULL-DOMAIN CONSTRUCTIVE PROOF NOT CLOSED |
| 7 | TORSO_INNER | TORSO_INNER: rho≤86/100 且 y∈[-285/1000,47/100] | NOT PASS | SPOT CERTIFIED (inner_bot_tie_exact cmp=0) |
| 8 | ARM_UPPER_L | R-DEC 精确圆台/胶囊原语闭域；part_id=8 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 9 | ARM_UPPER_R | R-DEC 精确圆台/胶囊原语闭域；part_id=9 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 10 | ELBOW_L | R-DEC 精确圆台/胶囊原语闭域；part_id=10 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 11 | ELBOW_R | R-DEC 精确圆台/胶囊原语闭域；part_id=11 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 12 | FOREARM_L | R-DEC 精确圆台/胶囊原语闭域；part_id=12 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 13 | FOREARM_R | R-DEC 精确圆台/胶囊原语闭域；part_id=13 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 14 | WRIST_L | R-DEC 精确圆台/胶囊原语闭域；part_id=14 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 15 | WRIST_R | R-DEC 精确圆台/胶囊原语闭域；part_id=15 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |
| 16 | HAND_L | HAND_L: 11 子原语并集 + palm 超越域 | NOT PASS | NOT RUN (T4 子代理 429 中断；沿用 T3 CONDITIONAL) |
| 17 | HAND_R | HAND_R: 同 HAND_L 镜像 | NOT PASS | 同 HAND_L |
| 18 | PELVIS | R-DEC 精确圆台/胶囊原语闭域；part_id=18 | NOT-PROVEN (生产证书) | UNCHANGED_FROM_T3 (研究层；生产证书 0) |

## 2. 本轮新增的独立数学证据（仅限已验证范围）

1. **HEAD (1)**：从原始多项式独立 4 变量 MPoly 精确符号复算 `Res_λ(C,S)`：Piece I `deg_v R=36` 紧、Piece II `deg_v R=6`；统一上界 36 成立。Yun 平方自由分层 + Sturm 计数交叉核验 8 组特化全一致；极点分支 gcd 分类完成（见 `04-HEAD-RESULTANT-DEGREE-PROOF.md`）。
2. **TORSO_SHELL (6)**：闭集五面片拓扑分解、参数盒超集覆盖下界定理、认证边界点见证上界；消除 3 假阳性、2 分母零异常、1 phantom 接缝；独立 oracle 与不同参数化修复原型在 15/15 缺陷/tie/邻域案例上 cmp 一致；非光滑结点 tie 由 L1–L7 精确有理不等式证明 `2δC=9/640<1`（见 `06-TORSO-ROOT-CAUSE-AND-FIX-PROOF.md`）。
3. **TORSO_INNER (7)**：四面片分解；`inner_bot_tie_exact` 精确 tie 双实现一致。

## 3. 全量审查仍未闭合项（如实保留）

- **18/18 全域精确 SDF**：未完成。CLAV (3)、HAND_L/R (16/17)、TORSO 全域构造性算法、跨部件组合均未闭环；HEAD 全域边界 QE 未闭合。
- **生产软件证书**：0/216（`NOT-PROVEN`）；**正式测试**：0/216（`NOT-RUN`）。
- **循环引用检查**：`03-proof-dependency-graph.json` 中逐部件给出了 `定义→引理→主定理→算法→证据→独立复核` 链；其中标为 `NOT RUN / NOT PROVEN` 的引理不得以“运行成功”替代数学完备性。
- **有限采样冒充全域证明**：T4 明确把 15/15 交叉验证限定为研究层案例闭环，不据此宣称全域证明。

## 4. 门禁影响

`G-P2F-PROOF` 第 1 项「18/18 数学证明」维持 `NOT PASS`；`3 个假阳性/2 次异常` 的根因级处理作为技术通过项提交 GPT 独立审查，但不自动通过门禁。
