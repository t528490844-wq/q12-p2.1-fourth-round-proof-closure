# 交付目录索引（T4，24 类交付项）

所有交付文件 SHA-256 见 `20-SHA256SUMS.txt`，完整清单见 `19-manifest.json`，逐字节文本镜像见 `text-mirror/`。

| # | 任务 §十三 交付项 | 路径 |
|---|---|---|
| 1 | 完整阅读入口 | `00-GPT-READ-FIRST.md` |
| 2 | 总体工程报告（含 §十五 六分类与 §十一 七状态） | `01-TOTAL-ENGINEERING-REPORT.md` |
| 3 | 18 部件证明文件 | `02-18-PART-MATHEMATICAL-PROOFS.md` |
| 4 | 完整证明依赖图 | `03-COMPLETE-PROOF-DEPENDENCY-GRAPH.md / 03-proof-dependency-graph.json` |
| 5 | HEAD 专项证明 | `04-HEAD-RESULTANT-DEGREE-PROOF.md` |
| 6 | CLAV 专项证明 | `05-CLAV-SET-AND-GAMMA-PROOF.md` |
| 7 | TORSO 缺陷根因及修复证明 | `06-TORSO-ROOT-CAUSE-AND-FIX-PROOF.md` |
| 8 | HAND 专项证明 | `07-HAND-PROOF.md` |
| 9 | 其余复杂部件证明 | `08-OTHER-COMPLEX-PARTS-PROOF.md` |
| 10 | 跨部件组合证明 | `09-CROSS-PART-COMPOSITION-PROOF.md` |
| 11 | 144 项软件证书矩阵（144 子集 + 216 全映射） | `10-144-OBLIGATION-MATRIX.md / 10-144-obligation-matrix.json` |
| 12 | 研究脚本和独立 oracle | `11-research-scripts-and-oracles/` |
| 13 | 完整执行日志 | `12-execution-logs/` |
| 14 | 反例及边界测试库 | `13-counterexamples-and-boundary-suite/` |
| 15 | 自动一致性审计程序 | `14-automated-consistency-audit.py / 14-automated-consistency-audit.json` |
| 16 | 14 项门禁审计报告 | `15-G-P2F-PROOF-14-GATE-AUDIT.md / 15-gate-audit.json` |
| 17 | G2 工程实施准备包 | `16-G2-ENGINEERING-PREPARATION-PACKAGE.md` |
| 18 | 未解决问题清单 | `17-UNRESOLVED-ISSUES.md / 17-unresolved-issues.json` |
| 19 | 授权阻断清单 | `18-AUTHORIZATION-BLOCKERS.md / 18-authorization-blockers.json` |
| 20 | 完整 manifest | `19-manifest.json` |
| 21 | SHA-256 校验清单 | `20-SHA256SUMS.txt` |
| 22 | 原始文件与文本镜像对应关系 | `21-TEXT-MIRROR-MAPPING.json / text-mirror/` |
| 23 | 交付目录索引 | `22-FILE-INDEX.md` |
| 24 | 复现说明及实际执行命令 | `23-REPRODUCIBILITY-GUIDE.md` |

## 附加审计与隔离证据

- `research-evidence-authenticity-audit.md` / `.json`：§九 八类真实性问题与沙箱复现。
- `isolation/`：§十 只读快照清单、完整 T3 镜像清单、执行方案与证据复制清单。
- `history-failed-runs/`：T4 历史失败与修订记录、子代理中断证据（未删除）。
- `status-dictionary.json`（位于 `11-research-scripts-and-oracles/t3-baseline-data/`）：五状态词典。
