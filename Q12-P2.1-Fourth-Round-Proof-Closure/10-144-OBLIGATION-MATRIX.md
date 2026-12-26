# 144 项软件证书义务矩阵（T4 重算版）

完整机器可读数据：`10-144-obligation-matrix.json`（含 **144 子集** + **完整 12×18=216 映射**，`counted_in_144` 显式标记；每格至少 15 个指定字段，逐格含 `t4_review`、证据 SHA-256 与授权阻断标记）。

## 1. 五状态严格分离（不得前推后）

1. 研究证据存在（L1）
2. 研究验证通过（L2，仅限研究范围）
3. 软件证书准备完成（L3）
4. 生产软件证书完成（L4）
5. 正式测试通过（L5）

**本轮未提升任何 L2/L3/L4/L5**；L1/L2/L3 自动提升为 L4/L5 属禁止项。

## 2. 从底层 216 条目自动重算的统计

| 范围 | 条目数 | L1 | L2 | L3 | L4 | L5 | 正式软件证书 | 正式测试 |
|---|---|---|---|---|---|---|---|---|
| 144 子集（12 简单部件 × 12 SC） | 144 | 144 | 60 | 144 | 0 | 0 | NOT-PROVEN ×144 | NOT-RUN ×144 |
| 复杂 6 部件额外 72 格（`counted_in_144=false`） | 72 | 72 | 0 | 72 | 0 | 0 | NOT-PROVEN ×72 | NOT-RUN ×72 |
| **完整映射（12×18=216）** | **216** | **216** | **60** | **216** | **0** | **0** | **NOT-PROVEN ×216** | **NOT-RUN ×216** |

## 3. 144 子集逐格五状态表

| 义务 ID | SC | part_id | L1 | L2 | L3 | L4 | L5 | 正式软件证书 | 正式测试 |
|---|---|---|---|---|---|---|---|---|---|
| SC-01-P02 | SC-01 | 2 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P02 | SC-02 | 2 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P02 | SC-03 | 2 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P02 | SC-04 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P02 | SC-05 | 2 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P02 | SC-06 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P02 | SC-07 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P02 | SC-08 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P02 | SC-09 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P02 | SC-10 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P02 | SC-11 | 2 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P02 | SC-12 | 2 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P04 | SC-01 | 4 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P04 | SC-02 | 4 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P04 | SC-03 | 4 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P04 | SC-04 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P04 | SC-05 | 4 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P04 | SC-06 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P04 | SC-07 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P04 | SC-08 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P04 | SC-09 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P04 | SC-10 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P04 | SC-11 | 4 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P04 | SC-12 | 4 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P05 | SC-01 | 5 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P05 | SC-02 | 5 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P05 | SC-03 | 5 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P05 | SC-04 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P05 | SC-05 | 5 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P05 | SC-06 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P05 | SC-07 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P05 | SC-08 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P05 | SC-09 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P05 | SC-10 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P05 | SC-11 | 5 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P05 | SC-12 | 5 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P08 | SC-01 | 8 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P08 | SC-02 | 8 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P08 | SC-03 | 8 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P08 | SC-04 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P08 | SC-05 | 8 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P08 | SC-06 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P08 | SC-07 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P08 | SC-08 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P08 | SC-09 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P08 | SC-10 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P08 | SC-11 | 8 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P08 | SC-12 | 8 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P09 | SC-01 | 9 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P09 | SC-02 | 9 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P09 | SC-03 | 9 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P09 | SC-04 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P09 | SC-05 | 9 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P09 | SC-06 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P09 | SC-07 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P09 | SC-08 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P09 | SC-09 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P09 | SC-10 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P09 | SC-11 | 9 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P09 | SC-12 | 9 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P10 | SC-01 | 10 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P10 | SC-02 | 10 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P10 | SC-03 | 10 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P10 | SC-04 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P10 | SC-05 | 10 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P10 | SC-06 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P10 | SC-07 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P10 | SC-08 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P10 | SC-09 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P10 | SC-10 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P10 | SC-11 | 10 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P10 | SC-12 | 10 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P11 | SC-01 | 11 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P11 | SC-02 | 11 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P11 | SC-03 | 11 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P11 | SC-04 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P11 | SC-05 | 11 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P11 | SC-06 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P11 | SC-07 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P11 | SC-08 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P11 | SC-09 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P11 | SC-10 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P11 | SC-11 | 11 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P11 | SC-12 | 11 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P12 | SC-01 | 12 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P12 | SC-02 | 12 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P12 | SC-03 | 12 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P12 | SC-04 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P12 | SC-05 | 12 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P12 | SC-06 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P12 | SC-07 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P12 | SC-08 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P12 | SC-09 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P12 | SC-10 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P12 | SC-11 | 12 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P12 | SC-12 | 12 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P13 | SC-01 | 13 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P13 | SC-02 | 13 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P13 | SC-03 | 13 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P13 | SC-04 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P13 | SC-05 | 13 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P13 | SC-06 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P13 | SC-07 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P13 | SC-08 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P13 | SC-09 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P13 | SC-10 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P13 | SC-11 | 13 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P13 | SC-12 | 13 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P14 | SC-01 | 14 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P14 | SC-02 | 14 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P14 | SC-03 | 14 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P14 | SC-04 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P14 | SC-05 | 14 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P14 | SC-06 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P14 | SC-07 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P14 | SC-08 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P14 | SC-09 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P14 | SC-10 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P14 | SC-11 | 14 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P14 | SC-12 | 14 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P15 | SC-01 | 15 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P15 | SC-02 | 15 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P15 | SC-03 | 15 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P15 | SC-04 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P15 | SC-05 | 15 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P15 | SC-06 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P15 | SC-07 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P15 | SC-08 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P15 | SC-09 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P15 | SC-10 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P15 | SC-11 | 15 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P15 | SC-12 | 15 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-01-P18 | SC-01 | 18 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-02-P18 | SC-02 | 18 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-03-P18 | SC-03 | 18 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-04-P18 | SC-04 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-05-P18 | SC-05 | 18 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-06-P18 | SC-06 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-07-P18 | SC-07 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-08-P18 | SC-08 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-09-P18 | SC-09 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-10-P18 | SC-10 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-11-P18 | SC-11 | 18 | Y | Y | Y | N | N | NOT-PROVEN | NOT-RUN |
| SC-12-P18 | SC-12 | 18 | Y | N | Y | N | N | NOT-PROVEN | NOT-RUN |

## 4. 复杂 6 部件（1,3,6,7,16,17）额外 72 格摘要

额外 72 格 `counted_in_144=false`、`hard_gate_blocking=true`；L1=72、L2=0、L3=72、L4=0、L5=0。
其中 T4 有新增研究证据的格位：HEAD(1) 次数界独立复算；TORSO_SHELL(6) 缺陷根因闭环与 15/15 案例交叉验证及精确 tie 引理；TORSO_INNER(7) 精确底盖 tie 对照。**上述均处于 L1/L3 研究证据层，L2 全域研究验证仍未通过，L4/L5 仍为 0。**
CLAV(3)、HAND_L/R(16/17) 无 T4 新增闭环结果。

## 5. 15 个必填字段核对

`certificate_id, mathematical_proposition, algorithm, input_domain, expected_implementation_behavior, counterexamples_and_boundary_inputs, research_validation_result, formal_software_certificate_status, formal_test_status, evidence_files_and_sha256, dependencies, incomplete_reason, required_subsequent_authorization`（+ `sc_class/part_id/counted_in_144` 等扩展字段）。自动审计程序 `14-automated-consistency-audit.py` 逐格验证无缺失。
