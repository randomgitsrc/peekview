---
phase: P8
generated_by: 主 Agent
task_id: TPV0107
role: implementer
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

执行 P8 交付收尾，产出 `P8-release.md`。**不执行任何 git commit / tag / version bump**（由主 Agent 在 gate 通过后单独处理）。

### 必做的四件事

**1. 判定各 package 的 `bump_type` 意图**

`P2-design.md` 的 `packages` 声明为 4 项：`peekview` / `mcp_server` / `frontend-v3` / `docs`。
其中只有 `peekview` 与 `mcp_server` 在 `VERSIONS.json` 里有独立版本槽（当前 `0.28.0` / `0.12.0`）；
`frontend-v3` 与 `docs` 无独立版本槽，随 `peekview` 一起走。

主 Agent 已判定意图为 **`minor`**（新增完整 OAuth 授权服务器 + 四层授权模型 + MCP OAuth 接入，均为向后兼容的功能新增；`ApiKey.scopes` 是可空列，既有 Key 行为不变）。请你**独立核验这个判断**：
- 读 `CHANGELOG.md` 的 `[Unreleased]`（主 Agent 已写好 TPV0107 条目），确认内容与 `minor` 语义相符；
- 检查是否存在实际破坏性变更（是否有既有响应/行为被移除而非新增）。注意 P1 有一处 `[BASELINE_CHANGE]`：team × 有效 JWT 的 `write`/`delete` 由 200 改为 404——请判断这属于"修正错误语义"（patch/minor）还是"破坏性变更"（major）。

**2. 逐包执行发布检查命令**

对 `peekview` 与 `mcp_server` 各跑一遍并记录实际输出（`bump_version`/`bump-mcp-version` 的 dry-run 或等价检查，看你能否找到；若 Makefile 无 dry-run，就跑 `python3 scripts/sync_versions.py --check` 或直接核对 `VERSIONS.json` 与各包 metadata 的一致性）。

**3. 核对债务清单**

读 `{project_root}/agate-workspace/debt/tech-debt.md`，判断本任务是否有应当**登记**的新债务项。已知候选（请核实是否已在文件中，未登记则列出建议条目）：
- `allow_local` 旁路（P1 Q15 已裁决不纳入范围）
- `add_dirs` 根目录未做 allowlist（既有缺陷）
- share 链接对已归档 entry 仍返回正文（既有）
- AS 签名密钥默认回落会话 JWT 密钥（已文档化）
- `SettingsView` 移动端「用户管理」标题重复（既有）

在 `P8-release.md` 写 `debt_check:` 字段（`no_new_debt` / `registered: [...]` / `deferred: [...]`）。

**4. 临时资源清单核对**

按 P8 卡片要求核对临时产物，重点是：
- `<项目根>/.agate-tmp/` 是否被 `.gitignore` 忽略（`grep -n "agate-tmp" .gitignore`）
- 本任务产生的探针/一次性脚本是否已入库或已处于 gitignore 范围内
- 是否有应清理的残留（如 `/tmp/mcp-e2e*`、`/tmp/peekview-debug/`、`.agate-tmp/{probe-*,p6-*,judge*}`）

### 硬性产出要求

`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P8-release.md`

frontmatter 必须含：
```
phase: P8
task_id: TPV0107
type: release
parent: P6-acceptance.md
trace_id: TPV0107-P8-20261130
status: done
created: 2026-11-30
agent: implementer
bump_type: minor
packages: [peekview, mcp_server, frontend-v3, docs]
debt_check: <见上>
prod_touched: false
```

正文须含：
- 各 package 的 bump_type 与依据
- 发布检查命令的**实际输出**（不是"应该通过"）
- CHANGELOG `[Unreleased]` 条目确认（引用其首行，证明含 `TPV0107`）
- 债务清单核对结果
- 临时资源清单与残留处置
- **READY 前置自查**：交付物齐备 + CHANGELOG 含 task_id + bump_type 意图 + CI 全绿口径

### 约束

1. **只读纪律**：除 `P8-release.md` 外禁止写任何文件；**禁止 git commit / tag / push / bump-version**；禁止编辑源码/测试/CHANGELOG。
2. `[PROD_NOT_TOUCHED]`：不得触碰 `:8080` / `~/.peekview/` / pipx / 真实发布渠道（PyPI/npm token 不得使用）。
3. 命令加 `timeout`（测试 600s，其它 180s）。
4. **每条结论给实测输出**，不要写"已确认一致"这类无锚点结论。

### 输入文件

- `{project_root}/VERSIONS.json`、`CHANGELOG.md`、`Makefile`（找 bump/check 相关 target）
- `{project_root}/agate-workspace/debt/tech-debt.md`
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/{P2-design.md,P6-acceptance.md,P6.5-judge-verdict.md,P7-consistency.md,known-failures.md,known-violations.md}`
- `{project_root}/docs/process/release.md`（发布流程权威说明）

### 产出

`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P8-release.md`
</dispatch_guide>

<!-- AGATE_CARD_START -->
## 当前阶段卡片：P8

路径：phase-cards/P8-release.md
---
# P8 — 交付收尾

> 当前状态：[首次 / 重试 #N / 裁剪跳阶]
> 裁剪跳阶 → 确认 P1 phases 不含 P8 + internal_only: true + internal_only_reason 已声明 → 跳过，标记 READY
> ⑨ P8 subagent 化

## 如果是首次进入本阶段

1. 主 Agent 派发 releaser subagent（implementer P8 模式）执行交付收尾
   1.1 写 P8-dispatch-context-implementer.md（派发指引：目标/约束/上游关联/输入文件 + 客观查证信息）
2. releaser subagent 产出 P8-release.md，**不执行 git commit**
3. 主 Agent 执行 gate 验证 → 通过后同一 commit 提交交付收尾（CHANGELOG `[Unreleased]` 写本任务条目）——**不 bump version、不 tag**
   > **READY 前置 = 交付物 + CHANGELOG `[Unreleased]` 含 task_id + `bump_type` 意图 + 交付收尾 + CI 全绿（含 push 口径）；不含 version bump / tag。**
4. 主 Agent 执行 READY 收尾检查（参考 P8-release.md 临时资源清单）——**含 canonical 临时产物目录 `<项目根>/.agate-tmp/`**（受限 harness 下的探针/一次性脚本；其四项约定与「存在却未被忽略」的 P8 告警见 `platform-notes.md`「受限 harness 通用约束」，忽略片段见 `assets/templates/gitignore-fragment.txt`）
5. git add {AGATE_WORKSPACE}/tasks/{Txxx}/（含 .state.yaml + P8-release.md，若 .gitignore 忽略需 git add -f）
   ⚠️ **本次 commit 的 .state.yaml 须写 `phase: P8`**（phase = 本 commit 的产出阶段）——
   `pre-commit-gate` 对 `READY` 是跳过（不跑 `gate_p8`），**以 READY 提交会让 P8 gate 从不运行**。
   ⇒ **进入 READY 要单独再提交一次**（`phase: P8` 提交 P8 产出 → 再改 READY 单独提交）。
   `check-state-transition.py` 已机械校验「转 READY 时上一次已提交 phase 必须是 P8」
   （P1 声明 `internal_only` 从而合法裁剪 P8 时允许 P7）。
   ⚠️ 终态 DONE 收尾随任务终态 commit 一起，不要提前写 DONE
   （TAG0042 批 1：`agate-next` 亦**不预写**下一阶段，phase 一律由本 commit 的产出阶段写入。）

## 如果是重试

→ 读 agate/rules/state-transitions.md 确认 retry 上限（P8 MAX=2）

## 执行方式

releaser subagent（implementer P8 模式）执行以下交付收尾步骤：

1. 读取 P2-design.md packages 声明，确定各包的 `bump_type` 意图（major/minor/patch）
2. 为每个 package 执行发布检查命令
3. 更新 CHANGELOG `[Unreleased]` 写本任务条目（含 task_id）
4. 确认债务清单：读 `{AGATE_WORKSPACE}/debt/tech-debt.md`（若存在），在 P8-release.md 写入 `debt_check:` 字段（TAG0001 Phase 3）
5. 产出 P8-release.md（含 bump_type、CHANGELOG `[Unreleased]` 条目确认、debt_check 字段、临时资源清单）

> **注意**：releaser subagent 不执行 git commit，由主 Agent 在 gate 验证通过后亲自执行；**P8 不 bump version、不 tag**（发布由独立流程 + 人工授权入口触发，见 `state-machine.md` 发布授权说明）。

## 多包发布拆批（模式 2/3，条件触发）

> 仅当 P2 packages > 1 时适用。单包任务跳过本节。
> 并行上限 / 失败批 retry 见 dispatch-protocol「派发编排机制」并行规则。

多包发布时 P8 可拆批并行（模式 2 静态拆批 / 模式 3 并行）：

1. 每个 package 派一个 releaser subagent（implementer P8 模式），各写 `P8-release-{pkg}.md`
2. 各 releaser 只处理自己包的交付收尾（`bump_type` 意图 + CHANGELOG 更新 + 发布检查命令）
3. 所有 releaser 返回后，主 Agent 派合并 subagent 整合唯一 P8-release.md
4. 合并 subagent 需交叉核对：各包版本号不冲突、bump_type 汇总一致、CHANGELOG 变更合并无遗漏
5. 主 Agent 在 gate 验证通过后统一执行交付收尾 commit（**不 bump version、不 tag**）

**合并机制**：单包时 releaser 直接产出 P8-release.md（不走合并）；多包时各 releaser 产 P8-release-{pkg}.md，合并 subagent 整合唯一 P8-release.md 供 gate 检查。

## releaser→主 Agent 交接

P8-release.md 中的**临时资源清单**是 releaser→主 Agent 的交接文件：
- releaser subagent 负责写入临时资源清单（本任务启动的临时服务/进程/数据/开发安装）
- 主 Agent 使用该清单执行 READY 收尾检查中的清理工作
- P8-release.md 由 releaser subagent 产出，主 Agent 不直接编写

## 前置条件

- [ ] P7-consistency.md 通过（无 BLOCKER / DESIGN_GAP 已配对）
- [ ] P2-design.md packages 声明（决定哪些包需要交付收尾检查）

## 产出规格

P8-release.md 必须包含：
- `bump_type: major / minor / patch`（**意图声明**——P8 不执行 version bump，发布由独立流程负责）
- `delivery` 字段——交付方式声明（P8 为**交付收尾**，须声明交付方式；缺失 → `check-gate.py P8` exit 1）。
  **非 legacy 任务**（TAG0050 批 F / F12）为**结构化** `delivery: {method, ref, reason}`：`method`
  非空；`method: none` 时 `reason` 必填；`method ≠ none` 时 `ref` 至少 1 项。legacy 任务保留子串判定
- `debt_check: none / reviewed`——债务清单确认留痕（TAG0001 Phase 3）：`none` = 本次无关注项（合法选项，不视为失败）；`reviewed` = 已核对，建议正文附条目 id 清单。只查留痕存在，不查内容达标、不阻断发布
- CHANGELOG `[Unreleased]` 写本任务条目（含 task_id；载体 `check-changelog.py <task_id>`）
- 临时资源清单：本任务启动的临时服务/进程/数据/开发安装

## gate 规则

```bash
check-gate.py P8 $TASK_DIR
```

- bump_type 字段存在
- `delivery` 字段存在（缺失 → exit 1；交付收尾须声明交付方式）
- `debt_check` 字段存在（缺失 → exit 1；内容任意，含 `none` / 未关闭债务 → 不阻断，BDD-17）
- CHANGELOG `[Unreleased]` 含本任务 task_id——载体 `check-changelog.py <task_id>`
- 若任务在 `agate-workspace/roadmap/roadmap.md` 有关联 RM 条目（按 `task_id` 反查「关联任务」列），须先回写「状态」列为 `done`，否则阻断（RM-AG0043）

主 Agent **必须亲自执行**以下验证（不可跳过、不可委托 subagent）：
- 从 P2 packages 逐包读取发布检查命令并执行 → 全部 exit 0
- **P5 验证（TAG0016 BDD-14 精简为条件化表述，底线不变——至少一次客观验证动作不可省）**：
  跑 `python3 agate/scripts/check-p6-provenance.py --audit7-only $TASK_DIR`，读 stdout 的
  `AUDIT7_RESULT: <reuse_allowed|reuse_blocked|no_reuse_claim_possible>` 行判定：
  - `AUDIT7_RESULT: reuse_allowed`（exit 0）→ 复用同一份 `P5-test-results/`（不重新执行命令）
  - `AUDIT7_RESULT: reuse_blocked`（exit 1）或 `AUDIT7_RESULT: no_reuse_claim_possible`
    （exit 0 但结果非 reuse_allowed）→ 完整重跑 `gate_commands.P5`（exit 0 + failed==0）
   - **⚠️ 时序说明（原 DEBT0013，v0.78.2 起已消解）**：`check-protocol-consistency.py` 的 CHECK 7 已改为
     README badge ↔ **CHANGELOG 最新已发布版本**（**tag 无关**），故 release 流程中版本节/badge 更新后、
     打 tag 之前重跑不再报错——"发布进行中"（版本尚无对应 tag）判 **PASS + 提示**。
     ⇒ 发布顺序为 **先合 release PR → 合并后 main CI 绿 → 后打 tag → Release**；tag 指向校验由
     `.github/workflows/release.yml` 的「Verify tag points to matching commit」步承担
     （tag 名须等于 tag 所指提交的 badge 版本）。

## READY 收尾检查（P8 gate 通过后）— 主 Agent 亲自执行（不派发 subagent）

参考 P8-release.md 临时资源清单执行清理。以上检查项无 gate 脚本自动验证（已知缺口），**必须逐项实际执行检查命令**（如 `ps aux | grep debug` 确认服务已停止、`git status` 确认工作区干净），不得仅凭记忆打勾。

**提交前暂存面审查（凭证/临时物防泄漏，RM-AG0077⑤）**：
- [ ] **`git diff --cached --name-only` 已过目**，确认不含未忽略的临时目录/敏感文件
  - 背景：**项目侧** release 命令常直接 `git add -A`（如 `make bump-version`）。某任务实测它会 stage
    **162** 条路径、其中 **158** 条在未忽略的临时目录下、含 **10 个明文 token/cookie** ⇒
    **凭证入 git 历史不可逆**。协议侧无法改项目命令，故把这一步作为**提交前的显式检查**。
  - 若发现非预期路径：先补 `.gitignore`（片段见 `assets/templates/gitignore-fragment.txt`）再 `git reset` 重来，**不要**带着它们提交

**状态**：
- [ ] .state.yaml phase == READY
- [ ] {AGATE_WORKSPACE}/tasks/active-tasks.md 任务行状态已更新
- [ ] git 工作区干净
- [ ] 若本任务触发复盘（异常模式 / 发现机制缺口 / 高价值任务），复盘产出
  `tasks/{Txxx}/retrospective.md` 基于 `agate/assets/templates/retrospective-template.md`
  模板撰写

**测试环境已清理**：
- [ ] 调试服务/进程已停止
- [ ] 临时数据已删除
- [ ] 测试占用的端口已释放
- [ ] **canonical 临时产物目录 `<项目根>/.agate-tmp/` 已清理**（或确认无需保留物、已空）
  - 自查：`ls -A .agate-tmp 2>/dev/null`；含明文凭证/会话 token 的先删
  - 约束（受限 harness）：该目录须**已被 `.gitignore` 忽略**（`git check-ignore -q .agate-tmp`）、
    内部文件名**不得**匹配测试收集模式——两项均有 `check-gate.py P8` WARNING 兜底，
    完整约定见 `platform-notes.md`「受限 harness 通用约束」、忽略片段见 `assets/templates/gitignore-fragment.txt`

**开发环境已还原**：
- [ ] 开发安装已卸载
- [ ] 系统环境无污染
- [ ] 项目依赖恢复到发布版本

**协议一致性（改造协议自身的任务必做，TAG0001-0003 批次 D4 教训）**：
- [ ] **在干净 checkout 上跑一次 `check-protocol-consistency.py`**（`git clone` 到临时目录或 CI 兜底确认），0 ERROR
  - 原因：本地 worktree 的 `.worktrees` 路径过滤会掩盖任务产出文件的扫描问题，本地 0 ERROR ≠ CI 0 ERROR
  - 若无法干净 checkout，**至少确认 CI 的 consistency job 对本次 PR 通过**
- [ ] **确认任务产出目录（`docs/tasks/` 或 `{AGATE_WORKSPACE}/tasks/`）不被一致性检查器误扫**（若为 dogfooding 任务，任务产出应已在 `NARRATIVE_DIRS` 白名单）

**生产环境无残留**：
- [ ] 无 PROD_TOUCHED 标记（触发写 `[PROD_TOUCHED] {描述}`，未触发写 `[PROD_NOT_TOUCHED]`）
- [ ] 生产数据/API 未被测试写入

## 推进条件（全部满足才写 phase: READY）

- [ ] 交付收尾完成（`bump_type` 意图 + CHANGELOG `[Unreleased]` 含 task_id）+ P5 验证全绿（重跑或复用 `P5-test-results/`，见上方「gate 规则」条件化表述）
- [ ] READY 收尾检查全部通过

## 常见错误

1. **不重跑 P5 gate**：交付收尾后直接推进 READY，不确认测试仍全绿
2. **CHANGELOG [Unreleased] 留在模板状态**：未在 `[Unreleased]` 写本任务条目
3. **忘记清理测试环境**：debug server 还在跑、临时数据没删 → READY 不干净
4. **临时资源清单遗漏**：P4/P5 阶段启动的服务/安装的包没记录 → 清理时遗漏
5. **gate 不过 ≠ 你失败了**：红灯指向工作/设计的问题，不指向你。正确动作是诊断→退回/重试/PAUSED，不是修改产出让它变绿。

## 下游影响

- READY → DONE：任务完成，代码可合并/发布
- 本任务是 agate 链条的终点——P8 完成后任务状态转为 DONE

> 完成 → 任务 DONE
<!-- AGATE_CARD_END -->

<objective_info>
## 主 Agent 已实测的事实

| 项 | 实测值 |
|---|---|
| `VERSIONS.json` | `{"peekview": "0.28.0", "mcp_server": "0.12.0"}` |
| P2 `packages` | `[peekview, mcp_server, frontend-v3, docs]` |
| `CHANGELOG.md` `[Unreleased]` | **已写入 TPV0107 条目**（新增 5 条 / 变更 2 条 / 修复 4 条） |
| `agate-workspace/debt/tech-debt.md` | 存在（629 行、17 条表格行），**无 TPV0107 相关条目** |
| `make lint` | exit 0 |
| `make typecheck` | exit 0 |
| 后端全量 pytest | 1287 passed / 3 skipped / **0 failed** |
| 前端 | 1550 passed / 4 skipped / 0 failed |
| MCP | 332 passed / 6 skipped / 0 failed |
| E2E（tpv0107 spec） | 15 passed / 0 failed |
| 各阶段 gate | P4=0、P6=2（结构化判据通过）、P6.5=0、P7=0 |

## 未验证断言（你须自行核实）

1. **`bump_type: minor` 是否恰当**：主 Agent 判定的依据是「新增功能且向后兼容」，但 `[BASELINE_CHANGE]` 那处 200→404 是否构成破坏性变更，主 Agent **未做产品语义判断**。
2. **Makefile 是否有 bump 的 dry-run / check target**：主 Agent 未查。
3. **CI 是否全绿**：本任务全程在本地验证，**未跑 GitHub Actions**（无远端触发）。P8 的「CI 全绿」口径需说明实际状态。
4. **临时资源残留**：主 Agent 未系统盘点 `.agate-tmp/` 与 `/tmp/` 下的本任务产物。
</objective_info>
