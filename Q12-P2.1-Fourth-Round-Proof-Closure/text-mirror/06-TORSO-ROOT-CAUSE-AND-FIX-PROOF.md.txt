# TORSO 缺陷根因及修复证明（T4 第一优先级）

任务：`Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05`；对象：`TORSO_SHELL (6)` / `TORSO_INNER (7)`。
未修改任何生产代码；以下均为独立研究环境中的精确有理（`fractions.Fraction`）推导与复算。

## 1. 原始几何定义（从 `q12/ruleVersion.js` L109–141 与 `q12/regions.js` 独立重推）

- `D = 31/50`，`rho(x,y,z) = sqrt(x^2 + (z/D)^2) / R(y)`。
- `R(y)` 由 5 个规范升段定义（smoothstep `S(u)=u^2(3-2u)`），在结点处连续：
  `(-3/10, -3/25): 17/200 + 73/1000 S(u)`；
  `(-3/25, 1/50): 79/500 - 9/500 S(u)`；
  `(1/50, 9/50): 7/50 + 3/100 S(u)`；
  `(9/50, 17/50): 17/100 + 27/500 S(u)`（幂 `9/10`）；
  `(17/50, 1/2): 28/125 - 7/250 S(u)`。
- `T(x) = 1/2 - 3/40 S((|x|-7/200)/(13/50-7/200))`（夹到 `[0,1]`）。
- `Ω_6 = { -3/10 ≤ y ≤ 1/2, rho ≤ 1, y ≤ T(x), rho ≥ 93/100 }`；
  `int Ω_6 = { 93/100 < rho < 1, -3/10 < y < 1/2, y < T(x) }`；
  `∂Ω_6 = P_lat_out ∪ P_lat_in ∪ P_bot ∪ P_topflat ∪ P_topcurved`（五个闭面片，真实覆盖边界）。
- `Ω_7`：`rho ≤ 86/100` 且 `y∈[-285/1000, 47/100]`，四个闭面片。

## 2. 第三轮 8 个缺陷案例的根因定位（数学 / 算法 / 实现三层）

| 根因编号 | 症状（T3 实测） | 数学根因 | 算法根因 | 实现根因（文件/行） |
|---|---|---|---|---|
| T4-R1 | 3 例认证 `status='OK', near=True` 假阳性 | 把“参数区间上界”当成“已认证边界点”，`d²<δ²` 未由真实 `∂Ω` 点见证 | 椭圆/曲顶上界仅取 `best_ub` 就下 `cmp=0`（`torso_top_curved` L1048） | `q12_exact_prototype.py` L1044–1050；`point_iv/witness_point` 用区间 `Rc` 未证明点在椭圆上 |
| T4-R2 | 2 次未捕获 `AssertionError: denominator zero inside candidate interval` | κ 法向足公式分母 `AN/D2AN` 在对称轴/退化候选可为 0，却以断言代替数学定义 | 未对分母为零建立“非候选/另一参数图”数学分支 | `vendor/torso_exact.py` L1238；`q12_exact_prototype.py` L1147 |
| T4-R3 | phantom 接缝半径 `Rs=28/125` | `y_seam=9/50` 处真 `R(9/50)=17/100`，硬编码 `Rs=28/125` 导致 `rho≈1.3176>1` 伪边界 | 接缝半径未从 5 段 `R(y)` 共同端点推导 | `q12_exact_prototype.py` L1158–1165 |
| T4-R4 | 椭圆 z 坐标漏 `D` | `z = R_c cosθ` 与定义 `z = D R_c sinθ` 不符 | 导出点不在 `ρ=c` 椭球上 | `_ellipse_boundary_bnb` `point_iv/witness_point` |
| T4-R5 | 对称面候选丢失 | `if ok is None: continue` 静默丢不确定候选 | 对称分支未实现却未 fail-closed | `vendor/torso_exact.py` L1187–1191；`_ellipse_circle_cmp` restrict 50 次 |
| T4-R6 | 平顶盖截断直线弦边界缺失 | 平面区域 `y=1/2, |x|≤7/200` 的截断弦是 `∂Ω` 的 1D 边界 | `_flat_cap_cmp` 只判圆周，漏直线弦 | `q12_exact_prototype.py` flat cap 路径 |
| T4-R7 | 侧曲面与曲顶 `y=T(x)` 交界 1D 空间曲线缺失 | 交线 `rho=1 ∧ y=T(x)` 属于 `∂Ω` | 面片交界未单独覆盖 | 旧面片枚举 |
| T4-R8 | 结式消元伪根/漏读 | `point_roots` Store=2/Load=0、`skip` 未计 unresolved、单素数模平方自由 bailout | 不完备代数消元被标 `status='OK'` | `vendor/torso_exact.py` L1310–1313, L1340–1363, L1404–1414 |

**R2 原行为隔离复现（真实退出码/异常）**：`T4_r2_torso_orig_case0..3,6_v2` 复现 `UNRESOLVED:...UNRESOLVED_SYMMETRY_BRANCH`；`case3/6` 复现 `AssertionError: denominator zero inside candidate interval`（约 61.7 s）；`matrix/work/torso_denom/result.json` 独立复现同一异常（60.7146 s，输入 SHA `a293935b…` / `be47a037…`）。历史失败目录全部保留，未删除。

## 3. 根因级修复：两个独立实现

**A. 独立精确 oracle（`torso_oracle_t4.py`）**：零 R2/T3 导入，不用结式、不用 κ 分母、不用对称面假设。
1. 闭集五面片/四面片参数盒**超集**覆盖；子划分并集恒等于父盒 ⇒ 活跃堆参数域恒覆盖真实 `∂Ω`。
2. 下界超集定理：`min_B lb(B) ≤ min_{q∈∂Ω} ||p-q||²`，且随二分单调不减。
3. 上界**只**接受经精确有理判据证明属于 `∂Ω` 的点；`cmp=-1` 仅由认证 `UB<δ²` 触发，`cmp=0` 由全局 `lb==δ²` 与认证 `UB==δ²` 共同触发，`cmp=+1` 由全局 `lb>δ²` 触发；否则 `UNRESOLVED_BUDGET, near=None, cmp=None`。
4. 区间根幂 `pow_rational_root_iv` 端点精确化（`sl=0→wl=0`, `sh=1→wh=1`），消除 2^-64 伪半径。

**B. 根因修复研究原型（`torso_fixed_prototype_t4.py`）**：零 R2/T3 导入，也不导入 oracle；参数化与 oracle 不同：
- lateral：笛卡尔 `(y,z)` + `x=±sqrt(c²R(y)²-(z/D)²)`（oracle 用有理 Weierstrass 角图）；
- flat caps：`(rad,u,v)` 单位圆方形覆盖（oracle 用极坐标 `(r,t)`）；
- curved top：`(x,z)` 矩形盒 + `T(x)` 区间求值。
- 断言 5 段 `R(y)` 连续，无 phantom 接缝；无 `AN/D2AN` 除法；无对称面分支；椭圆 z 乘 `D=31/50`；无上界单独定 `cmp=0`；无候选静默丢弃。

## 4. 独立交叉验证结果（`T4_torso_crosscheck_v4`, `exit_code=0`, `all_ok=true`, 15.921 s）

result SHA-256：`b5f71bf09abf6be31d48dab11f421a202d307a1b14d181190f0e8ed27eb3bb34`。

- **8/8 T3 缺陷案例**：oracle 与修复原型均返回 `OK, cmp=+1, near=False`，且与 T3 独立 Fraction 参考 `certified_ref_cmp=+1` 一致（3 个假阳性 + 2 个分母零异常 + 3 个对称面 UNRESOLVED 全部消除）。
- **7/7 精确 tie/邻域案例**：`bot_tie_exact/minus/plus`、`top_tie_exact/minus/plus`、`inner_bot_tie_exact`，两实现 cmp 全一致（`0/-1/+1` 与 `0`），无任何 epsilon 或容差。
- **非光滑结点 tie**：`p=(7/50+1/500, 1/50, 0), δ=1/500`，`q*=(7/50, 1/50, 0)` 给出 `d²=δ²`。两个纯参数盒 B&B 在有限次划分内只能得到 `lb<δ²` 与 `ub=δ²`（`T4_torso_crosscheck_v3` 实测 `UNRESOLVED_BUDGET`，失败记录保留）。其原因是 `y0=1/50` 为 `R(y)` 局部极小（段 2 降、段 3 升），`R(y)-R(y0)=Θ((y-y0)²)`；任何含 `y0` 的有限区间下界都严格小于 `δ²`。

## 5. 非光滑结点 tie 的精确有理不等式引理（L1–L7，无 epsilon）

`T4_torso_knot_tie_lemma_v1`, `exit_code=0`, `all_ok=true`, result SHA-256：`7a251b2a56f321194d87042c4ec26600afaab30eb7a7bc94741b8245743a4867`。

- **L1** 局部二次主界：取 `h0=1/50`，`C2=135/49`、`C3=225/64`、`C=225/64`，对 `|y-y0|≤h0` 有 `0 ≤ R(y)-R0 ≤ C h²`（seg2 差 `=(9/250)v³≥0`，seg3 差 `=(3/50)u³≥0`；42 个有理网格点独立复核）。
- **L2** `C h0² = 9/1024 < δ = 1/500`。
- **L3** 角向极小：对 `R(y)≤R0+δ` 且 `D=31/50<1`，`s*=cosθ*=(R0+δ)/(R(1-D²)) > 1`，故 `min_θ d²` 在 `θ=0` 取得。
- **L4** `d² ≥ (δ-a)² + h²`，`a=R(y)-R0∈[0,C h²]`；`(δ-a)²+h²-δ² = h² - 2δa + a² ≥ h²(1-2δC) = h²(1-9/640) ≥ 0`，等号仅当 `h=0,θ=0`，即 `q*`。
- **L5** `|y-y0|>h0`：`h² > 1/2500 > δ²=1/250000`，所有面片自动 `>δ²`。
- **L6** lateral inner `c=93/100`：局部 `0.93R(y) ≤ 0.93(R0+9/1024)`，`x` 间隙 `=1343/128000 > δ`。
- **L7** 平底盖 `y=-3/10`、平顶盖 `y=1/2`、曲顶 `y=T(x)≥17/40` 均满足 `|y-y0|>h0`，由 L5 覆盖。

故 `min_{q∈∂Ω_6}||p-q||² = δ²`，**`cmp=0, near=True` 精确成立**。

## 6. 回归与边界测试库

`13-counterexamples-and-boundary-suite/` 含 8 个 T3 缺陷案例 dyadic 输入、tie/邻域规格与精确引理验证器；`T4_torso_oracle_tie_selftest_v4`（8/8，`exit_code=0`，result SHA `68bbececd6aed9d79ca1e2b4a1d12374370dc4d0a3fe51b16d64c90591659364`）覆盖底/顶/结点/内壳 tie 与 `±2^-60` 邻域。

## 7. 明确剩余缺口（不得提升为 PASS）

T4 已闭环**已知缺陷案例**与**一个精确 tie 引理**，但**任意 `(p,δ)` 的全域构造性候选完备与有限终止证明仍未闭合**；把 L1–L7 型 stationarity 引理推广到 5 段所有面片交界后，方可申请 TORSO 全域研究验证通过。生产端证书与正式测试保持 `NOT-PROVEN` / `NOT-RUN`。
