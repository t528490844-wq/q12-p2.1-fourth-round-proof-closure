# 复现说明及实际执行命令（T4）

环境：`Python 3.13.14`（`C:\Users\SHAONVDEMENG\.workbuddy-ai\binaries\python\versions\3.13.12\python.exe`）、`Node v22.23.4`、Windows 11；无任何第三方数值库（纯标准库 `fractions.Fraction`）。所有 Python 执行均带 `-I -B -X utf8`。

## 1. 只读快照与隔离基线

- 主快照 `isolation/snapshot-manifest.json`（54 个只读输入 + Git HEAD `e0171d8d45b189ed1034cab2a69570ecee786b44` + T3 1,039 文件 SHA 基线）。
- 完整 T3 镜像 `isolation/t3-full-snapshot-manifest.json`（1,039 文件，15.57 MB）；`t3_hash_errors=[]`。
- 执行方案：`isolation/PARALLEL-ISOLATION-EXECUTION-PLAN.md`（§十 10 条强制隔离）。

## 2. 实际执行命令（`W = C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work`）

```bash
# 精确多项式库自检（v1..v5 历史失败保留，v6 通过）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_unit_poly_selftest_v6 \
  --script "$W/scripts/test_t4_poly.py" --lib-files "$W/scripts/t4_poly.py" \
  --inputs-json "$W/scripts/inputs_empty.json" --timeout-s 600 --require-all-ok

# HEAD 4 变量 MPoly 精确符号结式（199.92 s，Piece I 36 紧 / Piece II 6）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_head_symbolic_recompute_v1 \
  --script "$W/scripts/head_symbolic_recompute.py" \
  --lib-files "$W/scripts/t4_poly.py" "$W/scripts/mpoly.py" \
  --inputs-json "$W/scripts/inputs_empty.json" --timeout-s 900 --require-all-ok

# HEAD Yun 分层 + Sturm 计数 + λ 区间恢复 + 极点分支（v1..v5 失败保留，v6 通过）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_head_deepen_v6 \
  --script "$W/scripts/head_deepen_t4.py" \
  --lib-files "$W/scripts/t4_poly.py" "$W/scripts/mpoly.py" "$W/scripts/head_symbolic_recompute.py" \
  --inputs-json "$W/scripts/inputs_empty.json" --timeout-s 1800 --require-all-ok

# TORSO 独立 oracle + 根因修复原型交叉验证（8 缺陷 + 7 tie/邻域 + 精确结点引理）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_torso_crosscheck_v4 \
  --script "$W/scripts/run_torso_crosscheck_t4.py" \
  --lib-files "$W/scripts/torso_oracle_t4.py" "$W/scripts/torso_fixed_prototype_t4.py" "$W/scripts/torso_knot_tie_exact.py" \
  --script-args "$W/scripts/torso_8_defect_cases.json" \
  --inputs-json "$W/scripts/inputs_torso_cases.json" --timeout-s 1800 --require-all-ok

# 非光滑结点 tie 精确有理不等式引理（L1–L7）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_torso_knot_tie_lemma_v1 \
  --script "$W/scripts/torso_knot_tie_exact.py" \
  --inputs-json "$W/scripts/inputs_empty.json" --timeout-s 120 --require-all-ok

# TORSO tie/邻域自检（v1..v3 失败保留，v4 8/8）
python -I -B -X utf8 "$W/scripts/isolation_runner.py" --task-id T4_torso_oracle_tie_selftest_v4 \
  --script "$W/scripts/test_torso_oracle_tie.py" \
  --lib-files "$W/scripts/torso_oracle_t4.py" --inputs-json "$W/scripts/inputs_empty.json" \
  --timeout-s 600 --require-all-ok
```

## 3. 关键结果 SHA-256（隔离运行 `out/result.json`）

- `T4_head_symbolic_recompute_v1`：`6d7221c43782c27964951e13ad80604b70606f87016735961bcb2e02042aa043`
- `T4_head_deepen_v6`：`7d6f9a64705ee081f58ca4840f5c6e04a4c33ff5afbf459647c33f2c6b5ae8c4`
- `T4_torso_crosscheck_v4`：`b5f71bf09abf6be31d48dab11f421a202d307a1b14d181190f0e8ed27eb3bb34`
- `T4_torso_knot_tie_lemma_v1`：`7a251b2a56f321194d87042c4ec26600afaab30eb7a7bc94741b8245743a4867`
- `T4_torso_oracle_tie_selftest_v4`：`68bbececd6aed9d79ca1e2b4a1d12374370dc4d0a3fe51b16d64c90591659364`
- `T4_unit_poly_selftest_v6`：`cb2ac7db4aa5d172bbe75d2a8b574dce54e312350df033d97c3bf10e3745dcee`

## 4. 交付一致性复核

```bash
python -I -B -X utf8 "$DEST/14-automated-consistency-audit.py"
```

该程序从 `10-144-obligation-matrix.json`、`15-gate-audit.json`、`03-proof-dependency-graph.json`、`19-manifest.json`、`20-SHA256SUMS.txt` 与 `21-TEXT-MIRROR-MAPPING.json` 底层数据自动重算全部统计，并逐文件复算 SHA-256 与文本镜像逐字节一致性；任何不一致返回非零。
