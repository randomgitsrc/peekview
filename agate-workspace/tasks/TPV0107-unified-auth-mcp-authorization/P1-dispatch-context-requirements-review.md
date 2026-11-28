---
phase: P1
generated_by: 主 Agent
task_id: TPV0107
role: requirements-review
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令，不是参考信息。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

独立评审 `P1-requirements.md` → 产出 `P1-review.md`（status ∈ approved / rejected / needs-revision）。

你是**只读角色**：产出是评审结论，不改 `P1-requirements.md`，不碰任何被评审文件。

### 约束

1. **`reviewed_bdds` 必填且必须等于 P1 的 BDD 集合**。`check-gate.py P1` 对非 legacy 任务做**集合相等**机械校验（不是"至少提到一个"）：
   ```yaml
   reviewed_bdds: ['1','2',...,'44']
   ```
   漏一个或多一个 → gate exit 1。写完后自己核对：从 P1 用 `grep -cE '^#### BDD-[0-9]+[a-z]?:'` 取出实际集合，与你的声明逐一比对。

2. **`status:` 初始 `draft`，评审完成后必须改为 `approved` / `rejected` / `needs-revision`**。gate 读 frontmatter 的 `status`，不读你的返回摘要——两者必须一致。

3. **`agent` 字段填 `requirements-review`**。填 `main` 会被 gate 直接 exit 1（主 Agent 不可自行批准评审）。

4. **review 结论必须引用具体 BDD 编号**，裸 `approved` 会被 gate 判假完成（`check-gate.py` 检查 `BDD-[0-9]` 引用）。

5. **只读纪律（强制）**：禁止 `git checkout -- .` / `git restore` / `git reset` / `git stash` / `git clean` / `git add` / `git commit` / `git switch -f`；禁止对真实仓库运行写类工具（`agate-inject-card.py` / `agate-md-field-set.py` / `agate-state-set.py` / `agate-task-init.py`）。需要跑验证就在 `cp -r` 副本或 `.agate-tmp/` 下做。事故先例：某次评审误跑 `agate-inject-card.py`，弄脏 47 个 dispatch-context 文件。

6. **格式约束**：本文件（及任何 dispatch-context / gate-diagnosis）禁止行首 `- PASS` / `- FAIL`。用"通过/失败"或加引号。P1-requirements.md 正文里的 BDD 条目不受此限。

### 评审重点（按 requirements-review 角色清单，另加本任务特定项）

**A. 可二值判定性（首要）**
- 44 条 BDD 逐条判断：Given/When/Then 是否可明确判 PASS 或 FAIL，有无"调整/部分通过"中间态
- 每条是否只有一个 Given-When-Then 场景（多场景须拆编号）
- `#### BDD-NN:` 格式与连续编号（主 Agent 已核：1..44 连续无跳号，无格式违规标题——但请你独立复核）

**B. 三条被 P0 3.3 明确警告过的高危判据（务必逐条查）**
- **BDD-7 / BDD-8**：C8 只能要求「**需要凭证才能成功的路径上**给出可区分认证失败」，且**不得**改变允许匿名路径的既有行为。若 BDD-7 写成"所有端点无效凭证一律报错"，或 BDD-8 缺失/不可判定，则它会导致实现阶段破坏匿名访问与私有资源 404 防枚举（`entry_service.py:89-104` 注释 N8）——这属于**必须打回的实质缺陷**。
- **BDD-16 / BDD-17**：必须分别覆盖 `Accept: */*` 与 `Accept: application/json`。主 Agent 实测两者响应不同（一个 200 HTML，一个 404 JSON "Entry not found"）。若只写一条或未覆盖 JSON，打回。
- **BDD-20 / BDD-21**：C22 要求撤销延迟有**量化指标**。若 BDD-20/21 写了一个**凭空猜测的数值**（如"必须 <100ms"）而无测量方法，或反过来完全没有可测判据，都打回。正确形态应是「测量方法可用 + 报告给出实测值」。

**C. 隐含需求覆盖（按角色清单五维度逐项标注）**
数据 / 前端 / 多端（API↔MCP 契约）/ 边界（空值、极大值、并发、时区、编码）/ 兼容（旧客户端、降级）。
特别检查下列**本任务特有**的隐含面是否被覆盖：
- 数据迁移：新增 AS 表后**旧版本回滚**时这些表如何处理？（P0 C31 要求迁移/升级/回滚文档）
- 多实例：`token_expire_days` 是 7 天，撤销若引入状态校验，**多实例缓存传播**是否被要求？（P0 D3 明确"缓存延迟如何计量"）
- 现有 `EntryShare`（P1 §2.6 认定的既有 Grant 类实体）：关系模型 BDD-4/BBD-5 是否真的覆盖它，而不是只覆盖新的 OAuth Client/Grant？
- 授权确认页（BDD-42）的 **CSRF** 保护：P0 C25 要求 CSRF 与授权确认流程有明确保护，是否落成可判定 BDD？
- API Key 与 OAuth Grant **同时呈现**时的权限交集（P0 8.3 I1："三者同时满足，交集非并集"）：BDD-30 是否真的能测出"并集实现"与"交集实现"的差异？

**D. frontmatter 声明与实际的一致性（重点，请独立核对）**
- `risk_level: high` 与任务实际风险是否匹配
- `phases` 为 P1–P8 全量：P1/P2/P4/P5/P6 不可裁是硬约束；本任务 P3 是否真的保留了有意义的 TDD（44 条 BDD 中确有大量可单测行为）；P7/P8 保留理由是否成立
- `domains: [backend, frontend, mcp, security]` 是否与实际改动面一致（漏域 → P2 不派该域评审 → 实现方向错）
- `packages` 四个：`peekview-backend` / `frontend-v3` / `mcp-server` / `docs`。**注意**：项目 `VERSIONS.json` 的键是 `peekview` 与 `mcp_server`，`frontend-v3/package.json` 的 name 是 `peekview-frontend-v3`，MCP 是 `@peekview/mcp-server`。P8 要按 `packages` 逐包跑发布检查——若名字与实际发版单元对不上，P8 会卡。**这是声明质量问题，请明确给出你的判断与建议修法**（是改名对齐实际发版单元，还是在 P2 阶段补包名映射）。
- `ceremony: full`：按 review-mapping，`ceremony: full` 任务 `phases` 必须含 P7（已含）。请核对是否还有其他 full 档要求。
- **`change_type: refactor`（请重点独立判断）**：主 Agent 已核实该字段的机制后果，仅陈述事实，不预判：
  - `phase-cards/P3-tdd.md`「refactor 任务：回归测试口径」明确写：声明 `change_type: refactor` 的任务**跳过 `check-tdd-red` 红灯步骤**，测试设计改用「复用既有用例 + 标注覆盖路径、不新增功能行为断言」的回归口径。
  - `phase-cards/P6-acceptance.md`「refactor 任务：回归验收口径」要求 P6 换用回归口径，且 `check-gate.py` 对 `change_type=refactor` 强制要求 `P6-acceptance.md` frontmatter `regression_pass: true` + `P6-evidence/regression.log` 存在，否则 gate exit 1。
  - 但 P1 正文 §8.2 对 P3 的保留理由写的是「**risk=high 必须走 TDD 红灯**」，且 44 条 BDD（如 BDD-16/17/19/26/27/34）描述的是**当前不存在**、需要新建的行为（OAuth AS、`.well-known` 端点）。
  - 请你判断：该任务是否真的属于 refactor（"本次重构仅改变内部实现，不改外部行为"），`change_type: refactor` 与 §8.2 的 TDD 声明是否自相矛盾，以及这对 P3/P6 的正确口径应当是什么。给出明确结论（可通过 / 打回 + 理由 + 建议改法）。**注意 `refactor` 是当前唯一受支持的 `change_type` 枚举值，若判定不应声明，正确处理是删除该字段（缺省 = 功能任务），不是改成别的值。**

**E. P1 纯净性**
- 有无掺入解决方案设计：具体库选型（authlib / Keycloak / Ory）、具体表结构（列名/字段）、具体 scope 字符串（`docs:read` 之类）、具体端点路径设计。P1 只定义"要解决什么"与"做完什么样算对"。若出现上述内容，打回。
- 特别是 D2–D3、D5–D12：P1 **不得**替它们拍板，只应把它们转成"必须被回答的问题"。请确认 §7 是"问题清单"形态而非"结论清单"形态。

**F. 同类扫描完整性（强制节，空白即打回）**
- 是否含命中数量 + 文件清单 + 逐条"本次处理/不处理 + 理由"
- 主 Agent 抽查过 analyst 的 progress，其中几条值得你复核真实性：`can_read_entry` 只有 **1 个消费点**、L4 另有 8 处散写；`require_admin` 生产消费点 **9 个**（P0 说 10）；`is_admin` 非测试命中 **103** 处。请抽查其中至少 2 条，自己 grep 验证，不能只信 P1 的自述。

**G. P0-brief 时效性质疑是否落盘**
- 无漂移也要有一行"已核对"；有漂移须写 `[P0_STALE: 具体漂移点]`。P1 §0 已写"无漂移"并列出 3 处数值偏差（D-a/D-b/D-c）——请判断这 3 处是否真属"轻微不阻塞"，特别是 **D-c**（`EntryShare` 在结构上已是 Grant）是否动摇了 P0 的 A6 推论、进而影响某些 BDD 的写法。

**H. NEED_CONFIRM / SUGGEST 处理**
- P1 写了 `[NO_NEED_CONFIRM]` 且声称 2 条 SUGGEST 已自行采纳。请核对这 2 条 SUGGEST 是否确实不涉及破坏性变更/业务方向（若涉及，本应 `[NEED_CONFIRM]` 交人判断）。

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（**评审对象**，875 行）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P0-brief.md`（上游简报，641 行，用于核对 P1 是否忠实于 C1–C32 / D1 / D4 / 8.3）
- `{project_root}/AGENTS.md`（项目约定、铁律）
- `{AGATE_WORKSPACE}/agents/project.md`（gate 命令、测试基线）
- `{agate_root}/phase-cards/P1-requirements.md`（P1 规格：BDD 格式、frontmatter 字段、裁剪规则）
- `{agate_root}/rules/review-mapping.md`（C8 评审映射、ceremony 档位要求）
- `{agate_root}/phase-cards/P3-tdd.md` 与 `{agate_root}/phase-cards/P6-acceptance.md`（仅读「refactor 任务」小节，用于 D 项判断）
- 源码按需抽查（验证同类扫描真实性）：`backend/peekview/auth.py`、`backend/peekview/api/_shared.py`、`backend/peekview/services/entry_service.py`、`backend/peekview/models.py`

### 产出文件字段

`FILE={AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-review.md agate-md-field-set --list` 查字段后逐个 `set`。
Header 值（主 Agent 已定）：
```
phase: P1
task_id: TPV0107
type: review
parent: P1-requirements.md
trace_id: TPV0107-P1-review-20261129
status: draft        # 评审完成后改为 approved / rejected / needs-revision
created: 2026-11-29
agent: requirements-review
```
外加 `reviewed_bdds`（见约束 1）。
</dispatch_guide>

<!-- AGATE_CARD_START -->
## 当前阶段卡片：P1

路径：phase-cards/P1-requirements.md
---
# P1 — 需求基线

> 当前状态：[首次 / 重试 #N]
> P1 不可裁剪（核心阶段）

## 如果是首次进入本阶段

1. 派发 analyst subagent → 产出 P1-requirements.md
   1.1 写 P1-dispatch-context-analyst.md（派发指引：目标/约束/上游关联/输入文件 + 客观查证信息）
2. 主 Agent 确认：BDD 验收条件 ≥1 条 + 无未决 NEED_CONFIRM
2.5 派发 requirements-review subagent（角色文件：{agate_root}/assets/review-roles/requirements-review.md）
     2.5.1 写 P1-dispatch-context-requirements-review.md（派发指引：目标/约束/上游关联/输入文件 + 客观查证信息）
    输入：P1-requirements.md
    产出：P1-review.md（agent≠main，含 BDD 编号引用 + 覆盖维度标注）
    review 不通过 → analyst 修改 → 再 review → … → approved（⑩迭代循环）
3. 预跑 check-gate.py P1（exit 2，主 Agent 自判）
4. git add {AGATE_WORKSPACE}/tasks/{Txxx}/（含 .state.yaml + 产出文件，若 .gitignore 忽略需 git add -f）
   ⚠️ 此时 .state.yaml 的 phase 保持 P1，不要提前写 P2——phase = 本 commit 的产出阶段
5. git commit -m "wf({Txxx}-P1): {摘要}"（phase=P1，P1 产出含 P1-requirements.md + P1-review.md）
6. P1 commit 完成后进入 P2：**phase 推进 P2 随 P2 产出 commit 一起**（P2-design.md + P2-review.md 就绪后），不是单独 phase commit

## 如果是重试

确认上一轮失败原因（BDD 不完整 / domains 声明错 / NEED_CONFIRM 未处理）
→ review 不通过时：analyst 修改需求 → 重派 requirements-review → 共享 retry 预算
→ 读 agate/rules/state-transitions.md 确认 retry 上限（P1 MAX=3）

## 前置条件

- [ ] P0-brief.md 完成（四字段齐全）

## 派发

- **角色**：analyst（`{agate_root}/assets/execution-roles/analyst.md`）
- **输入**：P0-brief.md（env_constraints / known_risks / executor_env）
- **输出**：P1-requirements.md
- **派发 prompt 模板**：`{agate_root}/assets/templates/dispatch-prompt.md`

## 复杂需求编排（模式 4，条件触发）

需求复杂（多来源 / 多模块 / 无法预先拆清范围）时，P1 可先派**侦察 subagent**（模式 4 先理解后拆，见 dispatch-protocol「派发编排机制」）读全貌后再拆需求：

1. 侦察 subagent 读 P0-brief + 相关上下文，产出拆分方案（拆成哪些子需求、各子需求的输入/产出/依赖）
2. 按方案派 analyst（并行或串行）分别产出需求基线
3. 合并时定义**合并语义**（在侦察产出中声明，P7 一致性检查依赖）：
   - **BDD 全局编号**：各子需求承接的 BDD 编号全局唯一（`#### BDD-NN:`），不允许各子需求各自从 1 编号
   - **包归属去重**：每个 BDD 明确归属唯一包，跨包的共享件单独列出，不允许两个子需求各写一份

## 产出规格

P1-requirements.md 必须包含：
- BDD 验收条件（至少 1 条，Given/When/Then 格式）
- `domains:` 声明（backend / frontend / mcp / security）
- `packages:` 声明（受影响的包/模块）
- `risk_level:` 声明（low / medium / high）→ 决定 P2 评审强度
- `ceremony:` 声明（thin / standard / full）→ 仪式深度档位（可选，缺省 standard，fail-closed：不声明或声明要素不满足一律按 standard 处理，不做薄化）
- `phases:` 裁剪声明（跳过哪些阶段 + 理由）
- `judge:` 启用声明（RM-AG0039 强制）：机制后新任务（P1 `created` ≥ `judge_required_since`，见 `agate/rules/dispatch.yaml`）P1 初始化须在 `.state.yaml` 写 `judge.enabled: true`——check-gate P1 机械校验（缺失/未启用 → exit 1）；历史任务（created < 截止或未声明）缺块 → 跳过
- `capability_requirements:` 能力需求声明（available / supplementable / GAP 三态）
- 无未决 `[NEED_CONFIRM]`（有则 PAUSED）；无待确认项时写 `[NO_NEED_CONFIRM]`

`risk_level`/`phases`/`packages`/`domains` 写在文件头 **frontmatter**（`---` 分隔块），不写正文。
**可直接复制的完整样例**：
```yaml
---
phase: P1
task_id: TAG0001           # 替换为实际任务编号
type: problems
parent: P0-brief.md
trace_id: T001-P1-20260101 # {task_id}-P1-{YYYYMMDD}
status: draft
created: 2026-01-01
agent: analyst
# ── v2.0 机器字段 ──
risk_level: low             # low / medium / high，必填
ceremony: standard          # thin / standard / full，可选；缺省 standard（fail-closed）
phases: [P1, P4, P5, P6, P8]   # list of P\d+，必填
packages: [pkg-a]           # list，必填
domains: [backend, frontend]  # list，必填
# 可选字段：override / implicit_coupling / coupling_checklist / internal_only /
# internal_only_reason / 跳过风险 / design_trivial / follows_existing_pattern
# ── RM-AG0039 judge 启用声明（写在 .state.yaml，非 P1 frontmatter）──
# 机制后新任务（P1 created ≥ judge_required_since，rules/dispatch.yaml "2026-08-22"）必须
# 在 .state.yaml 写 judge.enabled: true——check-gate P1 机械校验，缺失/未启用 → exit 1
# ── v2.0 refactor 任务类型声明（可选，缺省 = 功能任务）──
# change_type: refactor   # 当前仅支持 refactor；枚举非法值由 frontmatter schema 拦截
# ── TAG0007 项目阶段声明（可选，缺省 = established，向后兼容）──
# project_phase: bootstrap   # bootstrap（0→1 新项目）/ established（既有项目，缺省值）；
#                             # bootstrap 时 P2 architect 需额外产出 P2-skeleton.md（骨架声明）
# ── TAG0006 UI/UX 渲染形态声明（可选，presence 语义：缺失 = 常规布局型默认，不红基线）──
# ui_render_shape: render_component   # str，规范形态值：layout（布局型）/ render_component
#                                     # （渲染组件型，仅举例 OpenGL/WebGL/Canvas/图表/模型/特效/
#                                     #  地图/数字地球）/ temporal_effects（时序特效型）；开放集合可扩
# ui_ux_dimensions: [渲染正确性, 动效时序]  # list，从 UX 分类框架选适用维度；渲染组件/时序特效
#                                     # 类形态必填，常规布局型可省略
# ── v2.0 标记"已解决/已确认"状态（可选，仅标记存在时写）──
# need_confirm_resolved: []   # list[str]：已解决的 NEED_CONFIRM 项描述（逐条匹配正文）
# suggest_resolved: []        # list[str]：已采纳的 SUGGEST 项描述
# scope_resolved: []          # list[str]：已解决的 SCOPE+ 项描述
# ── TAG0050 批 E/F 结构化字段（非 legacy 任务）──
# scope_plus: [{id: SP1, text: "增补项"}]   # list；P7 聚合，须被 scope_resolved 覆盖
# pruned: [{phase: P3, reason: "low 风险可裁", risk: low}]  # 跳过阶段；phases ∪ pruned == phase_universe（恒检）
---
```

**UX 类别 BDD 与分类框架（domains 含 frontend 时必做）**：frontend 任务的 P1 必须含至少一条
UX 类别 BDD，并按实际 UI/渲染形态声明 `ui_render_shape` + 从 **UX 分类框架**（布局结构/
渲染正确性/交互行为/动效时序/视觉呈现等示例性开放集合）选 `ui_ux_dimensions` 维度，类别写入
BDD 标题后缀（如 `#### BDD-3: 渲染正确性：...`）。判据必须可量化（渲染正确性 → 渲染结果对比 +
diff 阈值或输出断言；时序 → 帧/时间戳对齐；动效 → 过渡/动画关键帧与结束状态断言；手势交互 →
动作输入的坐标/参数量化），禁主观词。缺失形态声明/维度选择/UX BDD → requirements-review 打回，
P1 gate 在"声明了形态但维度为空"或"维度不在分类框架且未在 BDD 标题声明"时 exit 1。

**人工体验路径验收（强制节）**：任务产出含**用户可见页面**且**页面内容受 seed 数据影响**时，
P1 必须追加一条**人工体验** BDD，句式强制为「Given seed 数据 → 页面有内容」（验证用户按文档 seed 后
页面在人工体验路径下确实渲染出内容）；不得只用 fixture 或单测断言替代人工体验路径验收。

**NEED_CONFIRM 分级**：
- `[SUGGEST: 推荐 X，理由 Y]` - 有倾向但求确认。主 Agent 可自行采纳倾向（除非涉及破坏性变更/业务方向），不必问用户
- `[NEED_CONFIRM]` - 真无方向需人定夺。阻塞推进，主 Agent 问用户

## ceremony fail-closed 声明 checklist（TAG0019，BDD-7/8/9）

`ceremony:` 声明仪式深度档位（thin / standard / full），缺省 standard（fail-closed——不声明或声明要素不满足一律按 standard 处理）。声明 **thin**（薄仪式）时，P1 必须连同以下四要素一起声明，缺一 → check-routing exit 1，档位回退 standard：

1. **申请**：`ceremony: thin` 显式声明
2. **逐信号 checklist**：`coupling_checklist: [...]` 流式声明（判据 `^coupling_checklist:\s*\[`，复用 check-pruning）
3. **跳过风险评估**：`跳过风险:` 声明（复用 check-pruning 判据）
4. **P5/P6 保留**：`phases` 含 P5 与 P6（薄化仪式不薄化验证，P5/P6 由 check-routing / check-pruning 双闸兜底）

不声明（存量/新任务缺 ceremony 字段）→ standard，不拦截。`ceremony: full` 的任务 `phases` 必须含 P7（P7 不可裁，缺失由 requirements-review 审声明拦截，BDD-14）。

### M3 验收锚度量协议（BDD-12，机制文档供提取）

thin 档跳过 LLM 评审的 M3 验收锚四要素：

1. **评审轮数**指标：任务在 P2/P4 阶段派发的 LLM 评审 subagent 轮数（含重试轮）
2. **真实发现数**指标：评审产出中被采纳或阻止了真实问题的条数（排除非阻塞建议、排除机械检查可抓项）
3. **TAG0018 基线值**：4 场 LLM 评审 ≈0 净收益（17 条非阻塞 + 1 条真实发现且机械检查可抓）
4. **不达标决策规则**：「LLM 评审真实发现 ≈ 0 且机械 gate 已覆盖 → 回滚 standard」

## 同类扫描（强制节）

需求基线必须含一次**同类扫描**结论——被报告的那一处几乎从来不是唯一的一处。P0 卡片的「同类/影响面预判」给出粗粒度量级，P1 在此基础上把清单做实：

1. **扫描动作**：对问题涉及的关键符号（函数名、字段名、配置键、协议节标题、错误文案）用 grep/rg 扫全仓，记录**命中数量 + 文件清单**
2. **逐条判定**：每个命中标"本次处理 / 本次不处理 + 理由"。本次不处理的同类实例要么进 roadmap，要么写清为何不构成同一问题
3. **回归拦截**：若同类问题未来还会新增（不是一次性修完的存量），需求里要声明拦截手段（新增测试 / gate 脚本 / 文档约定），并转成对应 BDD
4. **结论落盘**：扫描结论写进 P1-requirements.md 正文（不是只写在 progress 里）；即使结论是"已确认只此一处"也要显式写出，空白不算做过
5. **机械门禁必须实测，不得推理**：凡本任务**新增或改名 `agate/scripts/` 下的脚本/文件**，除逻辑上的同类扫描外，还须对「**既有测试与 gate 是否会因这个新文件被触发**」做**实测**——把文件真放进仓库，跑一遍相关测试与 consistency，记录**实际**变红/告警的面。「凭推理判『不处理』」在本仓库已被证伪（TAG0036 M18：P1 推理判"不处理"，P2 评审实测才发现 SG.6 由绿转红）。登记面权威清单见 `agate/scripts/README.md`「新增脚本登记面」节（该节已区分**机械门禁**与**团队约定**，照单登记前先看类型列）。

同类扫描缺失 → requirements-review 打回（"只修被报告的那一处"是 agate 反复复发的反模式）。P2 的「影响面梳理」在本节结论上继续做候选方案级的影响域分析，三处（P0 预判 / P1 同类扫描 / P2 影响面梳理）同源、逐级细化，不重复劳动。

## verification_env vs supplementable 边界判断树

`capability_requirements` 三态（available / supplementable / GAP）和 `verification_env`（运行环境声明）经常被混用——TAG0009 的 11.7 小时就是把一个环境问题错标成 `supplementable` 导致的。P1 声明时按下面的判断树走：

```
先问：缺的是能力还是环境？
├─ 缺的是「agent 侧的能力」（看不见图 / 不会用某工具 / 没有某技能）
│   └─ 走 capability_requirements 三态：
│      ├─ 当前就有 ................................. available
│      ├─ 当前没有，但能通过派发子角色 / 注入 skill / 换工具补上 ... supplementable
│      │   （必须在需求里写清补充方式，否则等同 GAP）
│      └─ 当前没有且补不上 ......................... GAP（阻塞，PAUSED 交人工）
└─ 缺的是「运行环境」（服务没起 / 端口没通 / 数据库没建 / 依赖没装 / 平台不支持）
    └─ 走 verification_env 声明（不是 supplementable）：
       ├─ 环境可由主 Agent 用标准操作准备好 → P1 声明 verification_env，
       │   由主 Agent 按 dispatch-protocol.md「环境准备职责边界」统一准备
       └─ 环境本质不可得（权限/凭据/平台原生不支持）→ 这是不可重试类，
           按 dispatch-protocol.md「verification_env 失败处理协议」立即升级人工
```

**判别口诀**：换个更强的模型/角色就能做 → 能力问题（supplementable）；换谁来做都得先把服务起起来 → 环境问题（verification_env）。**把环境问题标成 `supplementable` 属于机制误用**，不算"环境故障"，不消耗验证轮次预算，应立即改正声明方式。

**环境验证轮次预算占位声明位**：声明了 `verification_env` 的任务，P1 需求里留一行轮次预算占位（默认止损轮次 = 2 轮，与阶段 `retries[Pn]` 独立计数），供 P5/P6 派发时由主 Agent 在 dispatch-context 中接续记录"当前第几轮 + 历次已排除假设"。数值与完整规则的权威定义在 dispatch-protocol.md「verification_env 失败处理协议」，本卡片不重写：

```yaml
verification_env: "debug server http://127.0.0.1:3001 + tests/fixtures/test.db"
verification_env_budget: "止损轮次 2（独立计数，不占 retries[P5]）；轮次追踪由主 Agent 在 dispatch-context 记录"
```

## P0-brief 时效性质疑

analyst 拿到 P0-brief 后不默认它仍然成立——立项与实际启动之间可能已经漂移（跨会话恢复、任务搁置后重启、从 PAUSED 恢复）。P1 阶段必须做一次时效性质疑，判据（严重 3 条 / 轻微 2 条）的权威定义见 P0 卡片「P0-brief 时效性自检（漂移判据）」，本节只定标记规则与处理方式：

**标记格式**（行首声明，一个漂移点一行，必须写出**具体漂移点**，不允许只写标记裸词）：

```
[P0_STALE: executor_env 声明的 CI 镜像已下线，当前实际跑在 ubuntu-24.04]
[P0_STALE: task 描述的 .sh 路线已全量 Python 化，目标方案本身不再成立]
```

**阻塞 / 记录二选一**（按漂移严重程度分流，不允许"既不阻塞也不记录"地含糊推进）：

| 漂移程度 | 处理 | 落盘 |
|---------|------|------|
| **严重**（命中 P0 卡判据 1-3 任一条） | **阻塞**：停止 P1，回 P0 重新立项 / 重做可行性分析 | P1-requirements.md 写 `[P0_STALE: 具体漂移点]` + 说明为何判定严重；主 Agent 按 PAUSED 或回 P0 流程处理 |
| **轻微**（不命中判据 1-3） | **记录**：更新 P0-brief 对应字段后继续 P1，不阻塞 | P1-requirements.md 写 `[P0_STALE: 具体漂移点]` + 已更新哪个字段 |
| 无间隔 / 已核对无漂移 | 继续 | 写一行"已核对 P0-brief 时效性，无漂移"，空白不算做过 |

## gate 规则

check-gate.py P1 → P1-review.md 存在 + status:approved + agent≠main + 含 BDD 编号锚点 → exit 2（BDD 编号格式为 `#### BDD-NN:`）；缺 P1-review.md / agent=main / 无锚点 → exit 1
P1 评审不可裁——所有任务都走独立 requirements-review，无例外

## 推进条件（全部满足才写 phase: P2）

- [ ] P1-requirements.md 含 BDD ≥1 条
- [ ] 含「同类扫描」结论（命中清单 + 逐条处理判定，"只此一处"也要写出）
- [ ] 若本任务新增/改名 `agate/scripts/` 下文件：登记面已按 `agate/scripts/README.md`「新增脚本登记面」节**实测**过（不是推理），并记下实际变红/告警的面
- [ ] P0-brief 时效性已质疑：无漂移则记录已核对；有漂移则含 `[P0_STALE: 具体漂移点]` 且已按阻塞/记录二选一处理
- [ ] domains / packages / risk_level / phases 已声明
- [ ] 无 [NEED_CONFIRM] 标记
- [ ] 无 status: GAP（supplementable 不阻，GAP 阻）
- [ ] P1-review.md status: approved（agent≠main，含 BDD 编号锚点）

## 常见错误

1. **BDD 写成技术实现而非用户行为**：BDD 应该描述"用户能看到什么/系统应该做什么"，不是"调用哪个 API"
2. **domains 声明不全**：漏了某个受影响域 → P2 不派该域的评审 → 实现方向错误
3. **capability_requirements 漏声明**：P6 验收时才发现需要但不可用的能力 → 返工。**frontend 任务
   漏声明 vision 视觉能力条目（need 含 visual/vision）→ P1 gate exit 1 硬拦**（check-gate.py
   `_gate_p1_vision_capability`）；声明形态但漏选维度 / 形态声明与 UI/渲染形态不符 →
   同样 exit 1
4. **gate 不过 ≠ 你失败了**：红灯指向工作/设计的问题，不指向你。正确动作是诊断→退回/重试/PAUSED，不是修改产出让它变绿。

## 下游影响

- P2 设计依赖 domains + risk_level 决定评审角色
- P6 验收逐条对照 P1 的 BDD（PASS/FAIL 总数必须 ≥ P1 BDD 总数）
- P7 一致性检查依赖 packages 声明做跨文件交叉核对

## 评审

P1 评审通用必有（所有任务都走 requirements-review），P2/P4 评审是 C8 域触发（见 review-mapping.md）——二者在"是否通用"上不对称，仅在"独立 subagent、agent≠main"上类比。P1 评审不可裁剪。
review 不通过 → analyst 修改需求 → 再 review（⑩迭代循环），直至 approved。

> 完成 → 读 phase-cards/P2-design.md


## P1 基线保护

P1-requirements.md 是需求基线，后续阶段（P2-P8）不应直接修改。如需变更（如 P4 发现 BDD 矛盾需补充注释），必须：
1. 主 Agent 显式批准
2. 在变更处标注 `[BASELINE_CHANGE: 理由]`
3. 不改 BDD 的 Given/When/Then 语义（只补充注释/优先级说明）
4. **隐含扩展同样要授权**（TAG0025 教训）：P3/P4 的实现细节若事实上扩展了 P1 验收标准的范围（新增豁免条件、放宽/收紧某条 BDD 的判定边界等），即使当下未产生"矛盾"，也视为需要`[BASELINE_CHANGE]` 授权的情形——授权内容必须回写 P1-requirements.md 正文，不得只存在于下游阶段的 dispatch-context 口头引用中
<!-- AGATE_CARD_END -->

<objective_info>
## 主 Agent 本轮已执行的机械检查（结果供参考，不替代你的独立判断）

| 检查 | 结果 |
|---|---|
| `check-frontmatter.py P1-requirements.md` | exit 0 |
| `check-pruning.py <task_dir>` | exit 0（0 mismatches） |
| `check-gate.py P1 <task_dir>` | exit 1，**唯一原因：`P1-review.md` 不存在**（即你的产出） |
| BDD 标题格式 | `grep -cE '^#### BDD-[0-9]+[a-z]?:'` → **44**；无违规格式标题 |
| BDD 编号连续性 | 1..44 连续，无跳号、无重复 |
| `change_type` 声明 | `refactor`（存在，见约束 D 项） |
| 契约等级 | `task_level = 2`；`requires = {judge: True, evidence_ref: True, prod_touched: True, results: True}` |
| 测试基线（实测） | 后端 **1223 passed, 3 skipped, 0 failed**（`make test-quick`，exit 0，33s，主 Agent 亲自跑）；analyst 另测得 collect-only **1226**、前端 **1531**、MCP **278** |

## 主 Agent 本轮实测的环境事实（可复核）

- 项目版本 `peekview=0.28.0` / `mcp_server=0.12.0`；工作树干净；HEAD `e776bd3b`
- `.well-known` 双 Accept 实测：`*/*` → `200 text/html`；`application/json` → `404` `{"error":{"code":"NOT_FOUND","message":"Entry not found: .well-known/..."}}`。机制在 `main.py` `serve_spa_catchall`（判 `api/`、`health` 前缀才 404，否则 `_prefers_json` 为真时转 `resolve_entry_raw` 当 slug 查）
- `pv_` 全权实证复现：admin 用自己的 `pv_` → `GET /admin/stats` 200、`GET /admin/users` 200、`DELETE /admin/users/{id}` **204**，victim `count=0`（用户被实际删除）
- `scope` 在 `auth.py` / `_shared.py` 均 **0 命中**；`oauth` 在 backend / frontend-v3/src / mcp-server/src 三处 **0 命中**
- MCP 传输只有 `StreamableHTTPServerTransport`（`server.ts:198`）；`StdioServerTransport` 零命中

## 未验证断言（主 Agent 派发时未验证，你若据此下结论须自行核实）

1. **P1 自述的同类扫描数字**（`can_read_entry` 1 个消费点 / `require_admin` 9 个端点 / `is_admin` 103 处）：主 Agent **只读了部分源码片段，未逐条复算**。约束 F 要求你抽查至少 2 条。
2. **analyst 声称补齐的 U1/U8/U11 实测结论**（disable 立即失效、Key 撤销 2.4ms、登出/改密后旧 JWT 仍 200）：主 Agent **未复跑**。这三条若被写成 BDD 判据，其**数值**可靠性未知；尤其「撤销延迟 2.4ms」是单实例测量，不能外推到多实例。
3. **`EntryShare` 是"既有 Grant 类实体"的定性**（P1 §2.6 / D-c）：主 Agent 读过 `models.py` 见到 `expires_at`/`max_views`/`revoked_at` 等字段，但**未实跑**「revoke 后立即失效」的完整链路（analyst 声称实跑过）。这是 D-c 与 BDD-4/5 覆盖判断的关键依据。
4. **`change_type: refactor` 的机制后果**：主 Agent 读了 `phase-cards/P3-tdd.md`、`phase-cards/P6-acceptance.md` 的 refactor 小节与 `check-gate.py` 的 P6 refactor 分支，**结论是事实陈述**（跳过 TDD 红灯、P6 强制 regression 双证）。但**未验证**在本任务的 level-2 契约（`requires.results: true`）下，P6 是否走结构化判据而绕过 refactor 分支——这会影响该字段的实际杀伤力，请你自己判断其严重性（是"机制风险"还是"已被契约兜底"）。
5. **authlib 的 AS 集成层覆盖范围**：来自 P0 的解包实测，主 Agent 未独立复核。P1 若把"authlib 无 Starlette AS 集成"当已定前提写进判据，属越界（那是 S1/D8 的输入）。
6. **`project.md:28` 的测试基线**（写 ~1068 / ~1215）**已漂移**：主 Agent 实测后端 1223 passed（另有 3 skipped）。P5 引用基线须实测，不得沿用 project.md 数值。
</objective_info>
