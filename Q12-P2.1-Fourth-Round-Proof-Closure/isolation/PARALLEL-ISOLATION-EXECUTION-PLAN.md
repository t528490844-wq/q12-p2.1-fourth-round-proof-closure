# T4 并行任务与运行资源隔离执行方案（实际执行版）

> 对应任务：`Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05` §十（强制要求）
> 本文不是口号式承诺，而是本轮已经落地执行的隔离机制、真实目录结构、快照哈希与运行记录说明。

## 1. 只读输入快照与版本锚定

所有研究脚本、第三方（R2/T3）原型与冻结几何源码均先复制到独立只读快照区后使用，原始文件一律只读不改。

- 快照根目录：`C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t4_isolated_work\readonly_snapshot\`
- 初始快照清单：`readonly_snapshot/snapshot-manifest.json`
  - SHA-256：`054853bcd8bb093ca80aee007787147c55594e52224b9b62251f392f7f7c397e`（252,834 B）
  - 创建时间（UTC）：`2026-12-26T05:33:36.154441+00:00`
  - 包含 54 条只读快照条目（R2 `research/*.py` 9 份、`research/vendor/*.py` 10 份、统一原型 `q12_exact_prototype.py` 及其 `vendor_p2` 7 份、冻结 `regions.js`/`ruleVersion.js`、27 份 T3 关键 JSON/py 证据）；逐条记录 `source_abs`、`snapshot_abs`、`bytes`、`sha256`。
  - 同时记录全部 **T3 交付目录 1,039 个文件**的逐文件 `bytes` 与 `sha256`（`t3_full_tree_digest`，Windows 扩展长度路径 `\\?\` 读取，`t3_hash_errors=[]`），作为终验“T3 原样未改”的哈希基线。
- 完整 T3 只读镜像快照清单：`readonly_snapshot/t3-full-snapshot-manifest.json`
  - SHA-256：`e0d015374e337cbc440a193572c4da6d270d84fd761bd5b6dbe6df10430dd127`（233,543 B）
  - 将 T3 全部 1,039 个文件（15.57 MB）逐字节复制到 `readonly_snapshot/t3_full_tree/` 并逐文件重新计算 SHA-256，使并行子任务只读取快照内的 T3 脚本和数据，**完全不进入原始 T3 目录执行任何脚本**。
- 冻结文件与基线 SHA（快照时已实测，终验将再次实测）：

| 对象 | bytes | SHA-256 |
|---|---:|---|
| `q12/ruleVersion.js` | 10,560 | `8e32cc76d3146259cbb9158588113364f8c01d19439e7ff2528fb879ea6e73e4` |
| `q12/regions.js` | 23,460 | `655421d7960ae5afc32559d4a121eeb3ed0bd84b2be0ad91a3ad3dca2970b1d2` |
| `q12/denseGrid.js` | 21,550 | `10588c92e46cdb2001e2eef13e058fd1ac0480ba9ef3d2904d5cb265c6a21f0a` |
| `q12/hash.js` | 7,948 | `8e5d136522bbf65eb081006a2998af76a05d621b9b78369cf13ed3d0f5624657` |
| `tests/q12/run_phase1_tests.mjs` | 73,695 | `e25b9d429a87fe24bc2cf51d17164b4b40644bd02da7b309d428d198e43a01d4` |
| `jarvis/ui/shapes/abstract_humanoid.js` | 32,060 | `144ab6dfb23a910e71452cde5ae500059bca428c241547ae5620490a1ed74092` |
| 冻结 r1.2 ZIP | 331,145 | `4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67` |
| `q12-test-vectors.json`（42 向量） | 22,373 | `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf` |

- Git 基线：HEAD = `e0171d8d45b189ed1034cab2a69570ecee786b44`，`git diff` / `git diff --cached` tracked 变更文件列表为空。

## 2. 主进程子进程级强隔离运行器

自研 `isolation_runner.py`（SHA 与源码见交付 `10-research-scripts-and-oracles/`）对每个执行任务执行以下硬约束：

1. 每个 `task_id` 对应唯一全新目录 `runs/<task_id>/`，内部再分私有子目录：
   - `work/`：主脚本与 `--lib-files` 的**私有副本**；子进程 `cwd` 固定为该私有 `work/`，因此脚本若写相对路径文件也只会落在自己的私有 `work/`；
   - `tmp/`：独立临时目录；`out/`：独立输出目录；`logs/`：独立 `stdout.log`/`stderr.log`；`home/`：独立 `HOME`/`USERPROFILE`。
2. **拒绝覆盖**：若 `runs/<task_id>` 已存在，运行器立即打印拒绝信息并返回退出码 `97`。因此任何失败历史（如 `T4_unit_poly_selftest_v1`～`v5`、`T4_torso_oracle_tie_selftest_v1`、`v2`）原样保留，绝不清理重跑。
3. **输入哈希双核验**：运行前计算每个声明输入（主脚本、库模块、`--inputs-json` 数据文件）的实际 SHA-256 并与期望值比较（`ok_pre`）；运行后再次计算 SHA-256（`unchanged_after_run`）。任何输入在运行期间被修改都会使运行器判定失败。
4. 子进程启动命令：`python -X utf8 -I -B <私有work脚本路径>`（`-I` 隔离系统 site 与用户 site，`-B` 禁止写字节码）。环境变量单独覆盖 `TMP/TEMP/TMPDIR/HOME/USERPROFILE`、`PYTHONDONTWRITEBYTECODE=1`、固定 `PYTHONHASHSEED=20261226`（或指定种子）以及 `T4_TASK_DIR/T4_TASK_OUT/T4_TASK_TMP`。不共享可写缓存目录。
5. **真实退出码与超时处理**：
   - 使用 `subprocess.Popen(...).wait(timeout=...)` 记录真实子进程返回码 `exit_code`；
   - 超时发生时，在 Windows 上使用 `taskkill /F /T /PID <pid>` 杀死整个进程树，记录 `timed_out=true` 与 `exception_text`，绝不把超时当 PASS；
   - **运行器自身退出码**：当且仅当 `exit_code==0`、未超时、输入前后哈希全部一致且（在 `--require-all-ok` 时）`out/result.json` 的 `all_ok` 字段严格为 `true` 时才返回 `0`；否则返回非零（`1`）。根除 T3 包装器恒 `exit 0` 的缺陷（已通过 `T4_unit_poly_selftest_v1`～`v5` 真实失败返回 `exit_code=1, runner_all_ok=false` 实证）。
6. 互不读取中间结果：任务之间不共享内存/管道/可写状态文件；每个任务只读入运行前已存在的固定只读输入（脚本与数据），不扫描其他任务正在生成的 `out/`。其他任务的最终结果只有在本任务结束后才由开发整合者读取。

## 3. 辅助研究任务的严格隔离（§十第 7～10 条）

- **外部 GLM 调用情况**：本轮**未启动任何外部 GLM 服务调用**（`GLM_EXTERNAL_CALLS = NOT_RUN`）。执行辅助研究的是本机 WorkBuddy 3 个独立并行子代理，全部按比第 7～8 条更严格或同等的只读快照约束运行。
- 3 个辅助子任务的可写根目录完全互不重叠：
  - `subagents/clav/`（CLAV 专项）：仅可写此目录（`work/`、`tmp/`、`runs/`、`out/`）；只读授权数据源仅为 `readonly_snapshot/`。
  - `subagents/hand/`（HAND、其余复杂部件与跨部件专项）：仅可写此目录；只读数据源仅为 `readonly_snapshot/`。
  - `subagents/matrix/`（144/216 义务矩阵与研究证据真实性审计）：仅可写此目录；只读数据源仅为 `readonly_snapshot/`。
- 主开发线（TORSO 原型修复、独立 oracle、HEAD 深度根恢复与紧性证明）只在 `scripts/` 与 `runs/` 下工作，与上述 3 个子任务目录物理隔离。
- 所有子任务在提示词中被明确禁止：
  - 写入 `C:\Users\SHAONVDEMENG\Desktop\Jarvis`、原始 T3 目录、T4 最终交付目录或彼此目录；
  - 读取工作区会话 transcript 或其他项目目录；
  - 执行任何 git 提交/tag 操作、网络上传、公网部署或 ZIP 打包。
- 主进程**不读取子任务正在写入的中间文件**，只在子代理返回完成通知后，才从各自 `out/` 读取最终报告与 JSON，并在独立的 `integration/` 目录中进行交叉核验与整合。

## 4. 独立整合目录与可追溯交付

- 独立整合目录：`C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t4_isolated_work\integration\`。
- 所有报告撰写、外部结论核对、脚本汇总先在 `integration/` 完成；原始子任务 `out/` 文件逐字节复制进入最终交付包并在 manifest 中记录 SHA-256（保留原始输入路径与 SHA 追踪，绝不在整合时悄悄改写子任务原始 JSON 而不注明）。
- 最终交付通过单一确定性打包脚本从 `integration/`、各子任务 `out/` 和 `runs/` 汇总写入全新独立目录：
  `C:\Users\SHAONVDEMENG\Desktop\Jarvis\deliver\v035\s151\Q12-P2.1-Fourth-Round-Proof-Closure\`
  （只新建，不覆盖任何已有交付目录；若目录已含成果文件，打包脚本默认拒绝覆盖非自身管理的文件或仅写入显式新文件。）
- 交付包内保留全部历史失败运行（自研多项式库 v1～v5、oracle 自检 v1/v2、原始 R2 假阳性与异常复现）和修订记录。

## 5. 防止重复计算与并行冲突的实际措施

- 重型原始 R2 `torso_near` 复现的 8 个案例拆成 8 个独立 `task_id`（`T4_r2_torso_orig_case0_v1`～`case7_v1`）并行执行，单案例超时上限 480 s（T3 最慢案例为 278.85 s），互不争抢同一输出文件；机器 16 逻辑核，主进程同时并行启动的重型 CPU 任务数控制在物理核容量以内，子代理以轻量解析与中小规模精确计算为主。
- HEAD 符号 5×5 Sylvester 行列式（4 变量 MPoly Leibniz 展开）只完整计算一次；其精确结果保存为 `head_symbolic_R_coeffs.json`（附 SHA-256）供深度分析脚本直接核验与复核，避免重复展开。后续深化脚本一次运行同时完成紧性常数读取、Yun 平方自由分层与根恢复。
- 每次运行记录 `command`、`python_version`、`env_overrides`、`start_utc`、`end_utc`、`wall_duration_s`、真实 `exit_code`、输入/输出 SHA-256，最终汇总进 `execution-records.json`。
