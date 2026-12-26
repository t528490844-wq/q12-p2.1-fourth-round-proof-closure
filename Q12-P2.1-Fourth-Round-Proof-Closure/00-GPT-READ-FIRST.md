# GPT 独立技术审查阅读入口（T4）

任务：`Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05`
交付目录：`Q12-P2.1-Fourth-Round-Proof-Closure/`

## 首要结论（请独立核验，勿据本摘要直接放行）

- `G-P2F-PROOF`：**NOT PASS**（PASS 1 / NOT PASS 6 / NOT PROVEN 3 / NOT RUN 1 / BLOCKED 3），`recommend_pass=false`，G2 实施授权未下达。
- 冻结基线：r1.2 ZIP `4f06165a…`，42 向量 `b796fa53…`，Git HEAD `e0171d8d…`，tracked diff 0 B；生产代码零修改。
- T4 新增实质证据集中在 TORSO 与 HEAD；CLAV/HAND 子代理因 429 失败，无 T4 闭环结果，沿用 T3 缺口并如实标注。

## 建议阅读顺序

1. `01-TOTAL-ENGINEERING-REPORT.md` — 总体结论、七类状态、最终报告六分类。
2. `06-TORSO-ROOT-CAUSE-AND-FIX-PROOF.md` + `11-research-scripts-and-oracles/torso_oracle_t4.py` + `torso_fixed_prototype_t4.py` + `torso_knot_tie_exact.py` + `12-execution-logs/T4_torso_crosscheck_v4/out-result.json` — 第一优先级根因修复与 15/15 交叉验证、结点精确 tie 引理。
3. `04-HEAD-RESULTANT-DEGREE-PROOF.md` + `11-research-scripts-and-oracles/head_symbolic_recompute.py` + `head_deepen_t4.py` + `12-execution-logs/T4_head_deepen_v6/out-result.json` — Piece I 36 紧 / Piece II 6 独立复算。
4. `02-18-PART-MATHEMATICAL-PROOFS.md` + `03-COMPLETE-PROOF-DEPENDENCY-GRAPH.md` / `.json` — 18/18 依赖链与缺口。
5. `05-CLAV-SET-AND-GAMMA-PROOF.md`、`07-HAND-PROOF.md`、`08-OTHER-COMPLEX-PARTS-PROOF.md`、`09-CROSS-PART-COMPOSITION-PROOF.md` — 未闭合项如实说明。
6. `10-144-OBLIGATION-MATRIX.md` / `.json` — 144 子集 + 216 全映射，15 字段，五状态分离。
7. `research-evidence-authenticity-audit.md` + `14-automated-consistency-audit.json` — 8 类真实性问题与自动重算。
8. `15-G-P2F-PROOF-14-GATE-AUDIT.md`、`16-G2-ENGINEERING-PREPARATION-PACKAGE.md`、`17-UNRESOLVED-ISSUES.md`、`18-AUTHORIZATION-BLOCKERS.md`、`23-REPRODUCIBILITY-GUIDE.md`。

## 核验命令

```bash
python -I -B -X utf8 14-automated-consistency-audit.py
```
按 `20-SHA256SUMS.txt` 复算全部文件 SHA-256；`text-mirror/<relpath>.txt` 与源文件逐字节一致。

## 绝对禁止

不修改生产代码、`q12/hash.js`、r1.2 冻结包、42 向量或 T3 交付；不提升 PENDING；不自行签批 G-P2F-PROOF 或 G2 实施；不上云部署。
