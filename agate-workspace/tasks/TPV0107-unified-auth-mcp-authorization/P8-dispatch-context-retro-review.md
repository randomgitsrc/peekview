---
phase: P8
generated_by: 主 Agent
task_id: TPV0107
role: review
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

对 `retrospective.md`（TPV0107 复盘）做**独立评审核实**，产出 `retrospective-review.md`。

**你不是来润色文字的。** 你的任务是核实这份复盘**说得对不对、说得全不全、有没有自我美化**。
复盘是主 Agent 自己写的，它天然有「把自己的失误写得轻、把自己的发现写得多」的倾向——
你的职责就是对抗这种倾向。

### 必须逐项核实的「事实断言」（这是核心工作）

复盘的第一节「事实基线」和第三节「发现的问题」里有大量可核实的事实断言。
**每一条你都要自己跑命令验证**，不得采信复盘的陈述。至少覆盖下列全部：

| # | 复盘的断言 | 你要核实什么 |
|---|---|---|
| A1 | "P2 架构评审实际 4 轮（architect → r2 → r3 → r4），协议 MAX=3 已超" | `ls *.dispatch-context*.md` 确认轮次；`grep MAX_RETRY_MAP check-retrospective.py` 确认 P2 上限值 |
| A2 | "P4 工程评审实际 5 轮（review-eng → r2..r5），协议 MAX=3 已超" | 同上 |
| A3 | "P4 安全审计实际 4 轮（cso → cso-r2 → cso-r3 → cso-r4）" | 同上 |
| A4 | "`.state.yaml` 的 `retries` **原为 `{}`**" | 查 `git log -p -- .state.yaml` 或历史 commit，确认复盘前确实是空。**这条很关键**——如果它原本就有内容，复盘第 1 条问题就是虚构的 |
| A5 | "派发 subagent 46 份 dispatch-context（含重派）" | `ls *dispatch-context*.md \| wc -l` 实测 |
| A6 | "因 subagent 空返回而重派 1（`p4-review-cso` 首轮失败无产出）" | 查 `orchestrator-log.md` 是否有 SUBAGENT FAIL 记录；确认是否**只有** 1 次（复盘可能漏记其他失败） |
| A7 | "P4 期间发现的实质缺陷 **9**（含 2 项我方自引入）" | 见 `P4-review.md` §3 的表格；**数一数实际是几条**，并判断哪些算"实质缺陷"、哪些只是文档/口径问题（复盘可能虚增） |
| A8 | "P6 首轮 43 PASS / 2 FAIL（BDD-1、BDD-36）" | 查 `P6-progress.md` / git 历史中的 P6-acceptance.md 早期版本 |
| A9 | "P6.5 judge 2 轮" | 查 `P6.5-judge-verdict.md` 的 trace_id 历史 + `PAUSED-resolution.md` |
| A10 | "P7 报 13 项不一致（7 WARNING + 6 NOTE）" | 查 `P7-consistency.md` 实际条目数与分级 |
| A11 | "新增债务 DEBT0023–DEBT0028，registry 22 → 28" | `grep -c "^id: DEBT" agate-workspace/debt/tech-debt.md`；核对编号连续性与内容 |
| A12 | "测试基线 后端 1287 / 前端 1550 / MCP 332 / E2E 15" | 自己跑一遍确认（后端 `make test-quick`、MCP `make test-mcp-unit`；前端/E2E 可选跑或查最近日志） |
| A13 | "提交数 11" | `git log --oneline origin/main..HEAD \| wc -l` |

**对每条给明确判定**：`核实成立` / `不成立（实际是 X）` / `部分成立（说明偏差）`。

### 然后评估四件事

**B1. 归因是否正确**
复盘第三节 8 条问题各标了 `归因层面: 机制缺口 / 执行错误`。逐条判断标注是否恰当：
- 标「机制缺口」的，是否真的是**协议/脚本/模板没定义**？还是其实协议有规定、只是没遵守（那应是执行错误）？
- 标「执行错误」的，是否真的是**协议有定义但没遵守**？还是协议本身没覆盖（那应是机制缺口）？
- **特别审查**：问题 2（judge verdict_hash）、问题 3（check-changelog 全角括号）、问题 4（verify-wheel 假绿）
  这三条是否真的属于「协议/工具缺口」而非「使用者没读文档」。请实际打开对应脚本读源码判断。

**B2. 有没有漏掉的重要问题**
复盘是自述，可能回避了某些更严重的问题。请你从证据反推，至少检查：
- `orchestrator-log.md` 里有没有明显失误但复盘没提？
- `P4-review*.md` / `P6.5-judge-verdict.md` / `P7-consistency.md` 里指出了哪些主 Agent 的问题，复盘是否都覆盖了？
- 有没有「过程违规」被复盘淡化？（如 P6 阶段改源码、账本改写尝试、`--no-verify` 边界、生产环境保护）
- 复盘自称「全程隔离、PROD_NOT_TOUCHED」，是否属实？（查 `~/.peekview/` 的 mtime 与 `/tmp/peekview-debug` 的使用）

**B3. 「做得好的」是否站得住**
复盘第二节列了 4 条可复用模式。判断：
- 这些是否真的是本次**有效的**做法，还是事后归纳的漂亮话？
- 「7 个实质缺陷由独立评审发现」这个数字是否准确？（对照 A7 的核实结果）
- 有没有把"本该如此"（如写了 dispatch-context）包装成"做得好"？

**B4. 改进措施是否可落地**
第四节 7 条措施，每条判断：
- 落点是否具体到**文件/字段/函数**？
- 是否可执行、可验证？
- 有没有"以后注意"式的空话？

### 输出要求

`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/retrospective-review.md`

frontmatter 必须含：
```
phase: P8
task_id: TPV0107
type: review
parent: retrospective.md
trace_id: TPV0107-retro-review-20261130
status: done
created: 2026-11-30
agent: review
review_verdict: <accepted | needs-revision | rejected>
facts_verified: <N>/13
facts_disputed: <N>
prod_touched: false
```

正文须含：
1. **事实断言核实表**（13 条逐条：断言 / 你的实测 / 判定）
2. **归因审查**（8 条逐条：原标注 / 你的判断 / 是否同意）
3. **遗漏问题清单**（有则列出，无则明说"未发现"并说明你查了哪些方面）
4. **「做得好的」可信度评估**
5. **改进措施可落地性评估**
6. **最终结论**：`accepted` / `needs-revision`（列具体需修项）/ `rejected`

### 判定口径

- `accepted` —— 13 条事实断言基本成立（允许 ≤3 条表述精度偏差）、归因无方向性错误、无重大遗漏、措施可落地。
- `needs-revision` —— 有事实断言不成立、或归因错位（机制缺口↔执行错误搞反）、或漏掉重要问题。
  **必须列出具体需修项**，供主 Agent 修订。
- `rejected` —— 复盘存在虚构事实或系统性自我美化。

### 约束

1. **只读纪律**：除 `retrospective-review.md` 外禁止写任何文件；禁止 git 写操作；禁止编辑源码/测试/复盘本身。
2. `[PROD_NOT_TOUCHED]`：不得触碰 `:8080` / `~/.peekview/` / pipx。**注意**：核实生产环境保护时只做**只读**检查（`stat` mtime、`ps`），不要启动或修改任何服务。
3. 命令加 `timeout`（测试 600s，其它 180s）。并发跑两遍全量 pytest 会因固定端口相撞，**串行**跑。
4. **不要客气地放过问题**——但也**不要为了显得严格而虚构问题**。每条结论都要有实测锚点。

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/retrospective.md`（**被审对象**）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/` 下的 `orchestrator-log.md`、`P4-review.md`、`P4-review-eng.md`、`P4-review-cso.md`、`P6-progress.md`、`P6.5-judge-verdict.md`、`P7-consistency.md`、`PAUSED-resolution.md`、`known-failures.md`、`known-violations.md`、`.state.yaml`、`gate-events.jsonl`
- `{project_root}/agate-workspace/debt/tech-debt.md`
- `{agate_root}/scripts/{check-retrospective.py,check-judge-verdict.py,check-changelog.py}`、`{project_root}/Makefile`
- `{agate_root}/assets/templates/retrospective-template.md`（**复盘应在多大程度上符合模板**，据此评）

### 产出

`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/retrospective-review.md`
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
## 客观环境信息（不含结论）

| 项 | 值 |
|---|---|
| 项目根 | `/home/kity/oclab/peekview` |
| 任务目录 | `agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/` |
| agate 根 | `/home/kity/.agate/v0.83.4/agate/` |
| 后端测试 | `make test-quick`（须用 `backend/.venv/bin/python`，裸 `python3` 可能缺依赖） |
| MCP 测试 | `make test-mcp-unit` |
| 前端测试 | `make test-frontend` |
| 已知坑 | 并发两遍全量 pytest 会因 `test_cli_remote.py` 固定端口 `18888+gwN` 相撞；串行跑 |
| 生产服务 | PID 169（pipx peekview serve :8080）、PID 326（npm mcp serve）——**只读观察，勿动** |

## 未验证断言

无（本节仅陈述环境事实）。
</objective_info>
