# 研究证据独立复现与真实性审计（T4）

机器可读版：`research-evidence-authenticity-audit.json`；实验原始结果：`12-execution-logs/matrix-authenticity/audit_experiments_results.json`。

## 1. 八类真实性问题逐项结论

| 类别 | 结论 | 证据 |
|---|---|---|
| 1_空断言和弱断言 | CONFIRMED_UPSTREAM | unified_comparator -O 下 47 处 assert 失效且 mutated schema 仍 all_ok=True；上游 R2 144 证书硬编码状态 |
| 2_硬编码预期 | CONFIRMED_UPSTREAM | 上游 R2 144 状态与真实运行结果不一致；本轮 T4 驱动自身曾出现 tie 期望符号写反（T4_torso_crosscheck_v3 失败记录保留，v4 修正） |
| 3_被测算法与oracle共用错误逻辑 | MITIGATED_IN_T4_TORSO | T4 独立 oracle 用 Weierstrass 角图，修复原型用笛卡尔 sqrt 分支与方形盖覆盖，零共享代码；HEAD 用独立 4 变量 MPoly Sylvester 与 t4_poly Sturm |
| 4_随机结果不可复现 | CONTROLLED | T4 运行器固定 PYTHONHASHSEED=20261226，无随机判定；t4_poly v6 自检使用固定种子随机组 |
| 5_异常被吞掉 | CONFIRMED_UPSTREAM_MITIGATED_IN_T4 | 上游 except_pass 2 处；T4 运行器记录真实 stderr/退出码，异常即非零出口 |
| 6_包装器返回0但子进程失败 | CONFIRMED_UPSTREAM_MITIGATED_IN_T4 | 沙箱复现 run_single_logged.py 子进程 exit 7/超时 后包装器仍 returncode 0；run_head_fixed_chain.py 步骤失败仍 CHAIN DONE False 且 exit 0；T4 isolation_runner.py 明确非零退出 |
| 7_人工维护状态与真实运行结果不一致 | CONFIRMED_UPSTREAM | 上游 R2/T3 报告计数错位；本轮所有统计由 14-automated-consistency-audit.py 从底层 JSON 自动重算 |
| 8_旧日志与新代码版本错配 | CONTROLLED_IN_T4 | T4 每次运行前后双核验只读输入 SHA-256 并写 meta.json；拒绝覆盖历史 run dir（return 97） |

## 2. 真实沙箱复现的关键缺陷

- `run_single_logged.py`：子进程 exit 7 / 超时后包装器仍 `returncode=0`（`WRAPPER_EXIT_0_WHEN_CHILD_EXIT_7`, `WRAPPER_EXIT_0_ON_CHILD_TIMEOUT_AND_EXIT_CODE_NONE`）。
- `run_head_fixed_chain.py`：步骤子进程 exit 3 且 `script_sha256_after` 为空，链路仍 `CHAIN DONE False` 且 `returncode=0`。
- `unified_comparator_spec_verify.py` `-O` 模式：47 处 `assert` 失效，mutated `additionalProperties=true` 仍输出 `all_ok=True`（`C4_python_O_mutated_schema_extraProps`）。
- AST 全扫描：105 个 `.py`，523 个裸 `assert`，`except_pass` 2 处；`torso_lateral_candidates` `point_roots` Store=2/Load=0。

## 3. T4 自身隔离与修正

- `isolation_runner.py`：每次运行独立 `work/tmp/out/logs/home`，输入 SHA 前后双核验，拒绝覆盖历史 run dir（97），退出码语义为 **nonzero iff 子进程失败/超时/输入变化/all_ok 不符**。
- T4 自身历史失败全部保留：`T4_head_deepen_v1..v5`、`T4_torso_oracle_tie_selftest_v1..v3`、`T4_torso_crosscheck_v1..v3`（其中 v3 暴露驱动期望符号写反与结点 B&B 局限，v4 修正）。
- `GLM_EXTERNAL_CALLS = NOT_RUN`；三个并行子代理在 429 频率限制后失败，matrix 部分真实沙箱产物纳入审计但不视为完成。
