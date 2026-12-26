# 18 部件完整证明依赖图（T4）

链规格：`part_id → 定义 → 引理 → 主定理 → 算法 → 证据 → 独立复核结果`；机器可读版见 `03-proof-dependency-graph.json`。

## 1 HEAD

- **定义**：HEAD: 两段 J(v) 变半径椭球 (Piece I v∈[-1,1/4], Piece II v∈[1/4,1])
- **引理**：L-H1 变量代换 v=(y-cy)/ry, G(v)=J(v)^2(1-v^2)；L-H2 L_corr=2ry^2 v-2ry·py_off-λG'(v) 与 C(λ,v) deg_λ=4；L-H3 4 变量 MPoly 5×5 Sylvester 120 置换精确行列式展开
- **主定理**：T-H 结式 R(v) 统一上界 36 成立；Piece I 36 紧，Piece II 实为 6
- **算法**：KKT 候选 + Sturm 隔离 + 区间 λ 恢复 + 特殊分支 gcd 分类
- **证据**：04-HEAD-RESULTANT-DEGREE-PROOF.md；T4_head_symbolic_recompute_v1；T4_head_deepen_v6；head_symbolic_R_coeffs.json
- **独立复核结果**：INDEPENDENTLY RECOMPUTED (degree bound & Yun/root counts); full-domain boundary QE NOT PROVEN
- **状态**：NOT PASS (研究次数界复算通过；全域精确边界未闭合)

## 2 NECK

- **定义**：R-DEC 精确椭球闭域；坐标按 binary64 dyadic 有理解释，δ>0 有限 binary64
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-E 精确 SDF + near⇔d≤δ (研究层)
- **算法**：P(λ) 平方自由化+Sturm
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 3 CLAV

- **定义**：CLAV: 两个圆台/胶囊交并遮挡域及 I₀ 与公共端盖圆盘
- **引理**：L-C1 严格集合内部/闭包/边界；L-C2 Γ 候选构造完备性 (未闭合)；L-C3 遮挡剔除正确性 (未闭合)
- **主定理**：T-C 严格集合命题成立；构造性算法候选完备性未闭合
- **算法**：Γ 候选枚举 + 遮挡剔除（T4 子代理中断，未产出最终验证）
- **证据**：05-CLAV-SET-AND-GAMMA-PROOF.md；T3 CLAV-boundary-set-proof
- **独立复核结果**：NOT RUN (T4 子代理 429 中断；沿用 T3 缺口)
- **状态**：NOT PASS

## 4 DELT_L

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=4
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 5 DELT_R

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=5
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 6 TORSO_SHELL

- **定义**：TORSO_SHELL: Ω_6={-3/10≤y≤1/2, rho≤1, y≤T(x), rho≥93/100}
- **引理**：L-T1 闭集边界五面片分解 ∂Ω_6=P_lat_out∪P_lat_in∪P_bot∪P_topflat∪P_topcurved；L-T2 参数盒超集覆盖 + 单调下界定理；L-T3 认证边界点见证上界；L-T4 R(y) 五段升连续，无 phantom 接缝；L-T5 非光滑结点 tie 精确有理不等式 (2δC=9/640<1)
- **主定理**：T-T 缺陷案例全域判定与 tie 可精确认证；通用全域构造性算法仍未闭合
- **算法**：独立精确 oracle (Weierstrass 角图) + 根因修复原型 (笛卡尔 sqrt 分支) + 认证上界
- **证据**：06-TORSO-ROOT-CAUSE-AND-FIX-PROOF.md；T4_torso_crosscheck_v4；T4_torso_knot_tie_lemma_v1；T4_torso_oracle_tie_selftest_v4
- **独立复核结果**：15/15 CROSS-VERIFIED + KNOT-TIE EXACT LEMMA; FULL-DOMAIN CONSTRUCTIVE PROOF NOT CLOSED
- **状态**：NOT PASS (缺陷根因闭环；全域构造性证书未完成)

## 7 TORSO_INNER

- **定义**：TORSO_INNER: rho≤86/100 且 y∈[-285/1000,47/100]
- **引理**：L-TI1 四面片闭边界分解；L-T2/L-T3 共享
- **主定理**：T-TI 研究缺陷案例判定一致；全域未闭合
- **算法**：同 TORSO 双实现
- **证据**：06-TORSO-ROOT-CAUSE-AND-FIX-PROOF.md；T4_torso_crosscheck_v4
- **独立复核结果**：SPOT CERTIFIED (inner_bot_tie_exact cmp=0)
- **状态**：NOT PASS

## 8 ARM_UPPER_L

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=8
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 9 ARM_UPPER_R

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=9
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 10 ELBOW_L

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=10
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 11 ELBOW_R

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=11
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 12 FOREARM_L

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=12
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 13 FOREARM_R

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=13
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 14 WRIST_L

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=14
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 15 WRIST_R

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=15
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)

## 16 HAND_L

- **定义**：HAND_L: 11 子原语并集 + palm 超越域
- **引理**：L-HD1 palm K_safe=59 条件分支；L-HD2 K_palm Sturm 根计数完备性 (未闭合)
- **主定理**：T-HD PATH B CONDITIONAL: rotY(±0.21) binary64 范数偏差<0.003
- **算法**：KKT/超越域候选 + 遮挡剔除 (未完成)
- **证据**：07-HAND-PROOF.md；T3 HAND-proof-closure
- **独立复核结果**：NOT RUN (T4 子代理 429 中断；沿用 T3 CONDITIONAL)
- **状态**：NOT PASS

## 17 HAND_R

- **定义**：HAND_R: 同 HAND_L 镜像
- **引理**：同 HAND_L
- **主定理**：T-HDR PATH B CONDITIONAL
- **算法**：同 HAND_L
- **证据**：07-HAND-PROOF.md
- **独立复核结果**：同 HAND_L
- **状态**：NOT PASS

## 18 PELVIS

- **定义**：R-DEC 精确圆台/胶囊原语闭域；part_id=18
- **引理**：UP/R2 KKT 正则驻点；统一比较器 strict-iff
- **主定理**：T-F 精确 SDF + near⇔d≤δ (研究层)
- **算法**：F(t)=U+wV 的 K=Q(w) 根隔离
- **证据**：T3 18-part-reaudit.json；T3 144-obligations-preparation.json
- **独立复核结果**：UNCHANGED_FROM_T3 (研究层；生产证书 0)
- **状态**：NOT-PROVEN (生产证书)
