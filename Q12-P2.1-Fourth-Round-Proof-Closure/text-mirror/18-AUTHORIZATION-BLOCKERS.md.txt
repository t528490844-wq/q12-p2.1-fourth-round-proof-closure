# 授权阻断清单（T4）

机器可读版：`18-authorization-blockers.json`；本任务本身不构成 G2 实施授权。

| ID | 阻断事项 | 需要 |
|---|---|---|
| T4-AUTH-01 | G-P2F-PROOF 14 项未 PASS（仅基线完整性 PASS） | Owner 签署门禁 PASS 或明确书面豁免 |
| T4-AUTH-02 | G1 规格锁未正式签批、D-20 书面实施授权未下达 | Owner 签署 G1 与 D-20 |
| T4-AUTH-03 | r1.2 冻结包与原始向量禁止重制/覆盖；生产文件白名单与 3 个精确接口未授权 | Owner 单独授权新基线重制与生产接口实施 |
| T4-AUTH-04 | OD-01～12 裁定与 PENDING 阈值未决 | Owner 裁定 |
| T4-AUTH-05 | GPT 独立技术审查与 Owner 最终决定未完成 | 提交本包至 GPT 独立审查 → Owner 决定 |
