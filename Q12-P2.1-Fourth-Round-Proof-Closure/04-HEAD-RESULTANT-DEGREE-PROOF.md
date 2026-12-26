# HEAD 结式次数界独立复算与全边界审查（T4）

任务：`Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05`。对象：`HEAD (1)`。
不预设第三轮 36 次正确；从 `q12/regions.js` L155–162 与 `q12/ruleVersion.js` L110 独立重推。

## 1. 原始多项式与变量定义

- `C.HEAD = { c=[0, 9/10, 1/100], rx=49/400, ry=7/50, rz=31/250 }`（精确有理）。
- 令 `v=(y-cy)/ry ∈ [-1,1]`；Piece I `v∈[-1,1/4]` 时 `J(v)` 为三次多项式，Piece II `v∈[1/4,1]` 时 `J=1`。
- 约束：`x'^2/rx^2 + z'^2/rz^2 = G(v) = J(v)^2 (1-v^2)`。
- 平移 `p` 到椭球中心：`pu, pv, py_off`；Lagrange `λ`；消元变量 `v`。
- 独立核对：`L_corr = 2 ry^2 v - 2 ry·py_off - λ G'(v)`，`C(λ,v)` 关于 `λ` 为 4 次。

## 2. 消元顺序与逐步次数

1. 由 `∂/∂x, ∂/∂z` 解 `qx = pu·rx²/(λ+rx²)`, `qz = pv·rz²/(λ+rz²)`（须排除 `λ=-rx², -rz²` 极点分支）。
2. 代入 `∂/∂v = 0` 得 `C(λ,v)`，`deg_λ C = 4`；表面约束 `S(λ,v) = qx²/rx² + qz²/rz² - G(v)`，`deg_λ S = 2`。
3. 消元顺序：`Res_λ(C, S)`（5×5 Sylvester 矩阵，120 置换精确行列式展开，4 变量 MPoly `(v,pu,pv,py)` 系数），再做 `v` 的平方自由化与 Sturm 根隔离。

## 3. 独立精确符号结果（`T4_head_symbolic_recompute_v1`, `exit_code=0`, `all_ok=true`, 199.921603 s）

result SHA-256：`6d7221c43782c27964951e13ad80604b70606f87016735961bcb2e02042aa043`。

- **Piece I**：`deg_v R = 36` 且最高项系数为**非零常数**
  `24552223374152018104523564253184 / 867361737988403547205962240695953369140625` ⇒ **36 为紧界**。
- **Piece II**：`deg_v R = 6`（比统一上界 36 更紧），最高项常数 `23532201 / 3906250000000000`。
- 因此**统一上界 36 成立**，但 Piece II 实际次数为 6；T3 若称两段均 36，应据此修订，不影响统一上界与安全侧复杂度界，但影响分段紧度与接口复杂度估计。
- 22 组 Piece I + 22 组 Piece II 参数特化中，generic `deg_R_exact = 36 / 6`；与独立 Bareiss 交叉核验全部 `equal_or_proportional=true`。

## 4. 分层、重根、极点与伪根排除（`T4_head_deepen_v6`, `exit_code=0`, `all_ok=true`, 16.148 s）

result SHA-256：`7d6f9a64705ee081f58ca4840f5c6e04a4c33ff5afbf459647c33f2c6b5ae8c4`；符号系数 dump `head_symbolic_R_coeffs.json` SHA-256 `6db294c7d6579e71a0636e0bae9084db2039c17d397466e2044f9d2b47041c2e`。

| 段 | 参数特化 | `deg_R` | 平方自由次数 | Sturm 开区间根数 | Yun 分层根数和 | 交叉 | 候选分类 |
|---|---|---|---|---|---|---|---|
| I | generic_1 | 36 | 33 | 1 | 1 | 一致 | 常规根 λ 区间恢复，`C∋0` 且表面残差 `∋0` |
| I | axis_pu_pv_zero | 36 | 19 | 0 | 0 | 一致 | 无开区间根 |
| I | axis_py_at_center | 36 | 19 | 2 | 2 | 一致 | 2 个偶重根，均判 `lambda_pole_z` / `lambda_pole_x` 特殊极点分支 |
| I | sym_px_zero_pu0 | 36 | 26 | 1 | 1 | 一致 | 常规根 λ 区间恢复 |
| II | generic_1 | 6 | 6 | 1 | 1 | 一致 | 常规根 λ 区间恢复 |
| II | axis_pu_pv_zero | 6 | 4 | 0 | 0 | 一致 | 无开区间根 |
| II | axis_py_at_center | 6 | 3 | 0 | 0 | 一致 | 无开区间根 |
| II | sym_px_zero_pu0 | 6 | 5 | 1 | 1 | 一致 | 常规根 λ 区间恢复 |

- Yun 平方自由分层满足乘积恒等式与层间互素断言；Sturm 全多项式计数与分层之和逐例一致。
- 极点 `λ=-rx²/-rz²` 以 gcd 精确检出并单独分类；不会误当成合法 KKT 候选。
- 常规根通过 Sturm 保持二分收窄，直到 `C` 区间宽 `<10^-12` 且表面残差区间宽 `<10^-14`，同时断言 `C_iv` 与 `gres_iv` 含 0；命中精确有理中点时做精确残差验算。

## 5. 影响与剩余缺口

统一上界 36 经独立复算确认（Piece I 紧，Piece II 为 6）；分段紧度与未来接口复杂度估计应按 Piece II=6 修订。**全域精确边界 QE、超越/重根的全参数族证明与生产实现仍未闭合**；HEAD 门禁维持 `NOT PASS`。
