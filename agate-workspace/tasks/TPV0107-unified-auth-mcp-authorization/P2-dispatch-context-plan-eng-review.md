---
phase: P2
generated_by: 主 Agent
task_id: TPV0107
role: plan-eng-review
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

独立评审 `P2-design.md`（83 KB），产出 `P2-review.md`（status ∈ approved / rejected）。

你的立场是**工程经理**：架构和执行锁定。问的是"怎么做才不会后悔"，不是"做不做"。

### 为什么本任务 P2 评审不可省

- `risk_level: high`（认证与授权域，判错后果是越权访问，不是界面异常）
- `domains` 含 **backend + security**
- P1 留了 **Q1–Q16 共 16 个必须裁决的架构问题**，其中 **Q14 / Q16 是两个已知的语义冲突点**，Q2（撤销机制）、Q7（选型）、Q9（生命周期成对裁决）历史上都出过错（旧方案 TPV0105 在 TTL 与 refresh 上自相矛盾过）
- 本任务已明确「P0/P1 的旧口径不足」的先例：P1 复核已推翻 P0 的三处记录，你也要假设 P2 可能有错

### 评审重点（在角色清单基础上，本任务特别要查的）

**A. Q1–Q16 是否真的裁决了（最高优先级）**
- 逐条核对这 16 个问题是否有**明确答案**。写成"待 S1 确定""视实现而定"即视为**未裁决**。
- **Q14**（`EntryShare` 在 I1–I3 中的位置）与 **Q16**（admin 在 I1–I3 中的位置）是两个**已知语义冲突点**，必须给出可执行的裁决：
  - Q14：`EntryShare` 是"无 scope 但能读私有资源"的既有路径，当前行为 = 放行。若判其属 Grant 类，I2「缺省拒绝」与它直接冲突。设计必须在「补 scope 语义 / 给 I2 豁免并写明理由 / 判它不属 Grant 类」中选定，且不能自相矛盾。
  - Q16：现实现 `can_read_entry` 首行 `if entry.is_public or is_admin: return True`（`entry_service.py:97`）——admin **直接短路 L4**，而 I3 要求"L4 不被 L2 短路"。设计必须显式定义 admin 是"绕过 L4 的旁路"还是"合取式中的一个因子"，并与 BDD-32 的判据对齐。
- 检查 Q7（选型）是否**真的核实了依赖事实**，而不是转抄 P0 §8.1.1 的 authlib 结论。设计自称推翻了 P0/P1 的一处口径（「MCP SDK ≠ 完整 AS」→「MCP SDK 提供 Express 系 AS 骨架但只能在 Node 进程内生效」）——请核实这个新说法是否成立、是否有实测依据。

**B. 已定决策是否被遵守（D1 / D4 / 8.3）**
- **D1** 三条可判定含义：① AS 代码边界独立（不在 `auth.py` 内）② 不新增进程/端口/容器 ③ 状态设计上可分离。请核实设计是否逐条满足，而不是只喊口号。
- **D4**：Scope 粒度**必须由「58 API × 6 MCP 工具 × 风险」表推出**。请核对：设计是否真的从表推出类别数，还是直接定了 `docs:read`/`docs:write` 式先验划分（后者违反 D4）。
- **8.3**：I1/I2/I3 是否被落成**可测试的设计**，尤其 I2「缺省拒绝」——P0 已强调「现有 `pv_` 危险正因无 scope 被当作无限 scope」，若 OAuth 路径照抄该默认值就是复制缺陷。请确认设计没有复制该缺陷。
- **若发现设计有推翻 D1/D4/8.3 的实质依据**，检查设计是否按 P0 §8.5 写了「证据 + 影响 + 替代方案」三件套。**没有三件套就自行偏离 = 必须打回**。

**C. 候选方案是否为真方案（nudge 检查）**
- 设计给了 3 个候选（A 选定 / B / C 被 D1 排除）。请判断：
  - B 是否**实质不同**且**有真权衡**，还是稻草人陪衬
  - C 被 D1 排除的理由是否成立（"Node 侧 AS"是否真的违反 D1 的部署形态约束）
  - 权衡与选择理由是否自洽（gate 只查关键词，你要查实质）

**D. 影响面梳理三节质量**
- **改什么**：落点是否细到"哪个文件的哪个函数"，是否逐条关联 BDD 编号（不写"相关代码"）
- **不改什么**：是否包含 `allow_local` 旁路（主 Agent 已裁决不纳入范围，设计须登记为"已知不改"+ 理由 + 并确保 S2 的 L4 统一化覆盖 `delete_entry` 路径）
- **风险在哪**：每条风险是否有对应缓解措施；是否覆盖 P0 R5「Python/Node 两端权限逻辑漂移」

**E. gate_commands 是否可执行（本项目硬约束）**
- 项目 `project.md` 明确「gate_commands 必须引用 Makefile target，不手写裸命令」
- `ui_affected: true` → `P5_e2e` 必填（已有）
- 每 key 是否声明了 `{key}_timeout_seconds` 且档位合理（单测 120s / E2E 300-900s）
- **是否用 `&&` 拼多条命令**（短路会掩盖后半段，是项目明令的反模式）
- **你实际跑一遍这些命令**，确认它们真的能跑（P2 卡明确要求「检查 gate_commands 命令可执行性」，T075 教训：`python` 不存在导致 P3 gate exit 127）。注意：`make debug-test` 需要 `:8888` 在线，若不在线则记录"无法验证"而非判可疑。

**F. UI 设计节（ui_affected: true 必含）**
- 是否含渲染形态声明（须与 P1 的 `ui_render_shape: layout` 一致）+ 三维度（布局结构/交互行为/视觉呈现）+ 三类 checklist
- 设计提到两个前端新增：`SettingsView.vue` 新 tab + `OAuthConsentView.vue` 新路由
- **关键陷阱（BDD-43）**：`FRONTEND_ROUTES = frozenset({"", "explore", "settings/apikeys", "login"})` 是硬编码白名单，新路由不登记就会被 SPA catch-all 当 entry slug 查。请核实设计是否明确写了登记动作与验证方式。
- 视觉契约须为**可量化 DOM 度量**（宽度/高度/对齐/重叠/溢出五类），不收主观视觉。

**G. 45 条 BDD 是否都有设计落点（覆盖检查）**
- 抽查关键几条：BDD-7/8（无效凭证 vs 匿名，最易写错）、BDD-16/17（双 Accept 且**须在设/未设 master key 两种配置下分别验收**——P1 实测两者响应完全不同）、BDD-20/21（撤销延迟不写凭空毫秒值）、BDD-30/31/32（I1/I2/I3 反例对照）、BDD-45（CSRF 不得仅靠 SameSite）
- 若某条 BDD 在设计里找不到对应实现落点，属缺口，须指出

**H. minimal_validation 是否是真验证**
设计做了 5 项最小验证（含 AS 表 FK 策略的 PRAGMA 实跑、前端 E2E 基建实况、`.well-known` 路由顺序、authlib/组件选型、撤销机制原型）。请核实：
- 每项是否有**可复现的命令 + 实际输出**，不是纯推演
- 结论与输出是否一致（重点：AS 表 FK 的裁决——"不建外键"是否真的同时满足 BDD-28 的两条断言）

### 约束

1. **`status:` 初始 `draft`，完成后改 `approved` / `rejected`**（gate 读 frontmatter，不读你的摘要）。
2. **`agent` 字段填 `plan-eng-review`**（填 `main` 会被 gate exit 1）。
3. **只读纪律（强制）**：禁止 `git checkout -- .` / `git restore` / `git reset` / `git stash` / `git clean` / `git add` / `git commit` / `git switch -f`；禁止编辑 `P2-design.md` 或任何被评审文件。**唯一例外**：对你自己产的 `P2-review.md` 用 `agate-md-field-set.py` 写 frontmatter。
   - 需要跑验证：在 `.agate-tmp/` 下建自己的目录，或 `cp -r` 副本。**不要动真实任务目录**。
   - 特别注意：`make test-quick` 等命令会跑真实测试（只读，安全）；但**不要**改任何源码来"验证假设"。
4. **格式约束**：`P2-review.md` 禁止行首 `- PASS` / `- FAIL`（用"通过/失败"或加引号）。
5. **若提出"后续应重构 / 存在架构债"**，须用标准 DEBT 条目格式（模板 `{agate_root}/assets/templates/tech-debt-template.md`，`evidence` 必填，登记于 `{AGATE_WORKSPACE}/debt/tech-debt.md`）。不强制产出，一旦提就必须用标准格式。
6. **可以给 approved**：若 Q1–Q16 真的都裁决了、D1/D4/8.3 被遵守、影响面三节扎实、gate_commands 可执行、UI 节完整 → 判 approved。不要因为"总有可以更好的地方"而无限打回。
7. **不得放水**：Q14/Q16 若被含糊处理，或 D4 的 Scope 粒度是先验定的而非从表推出，或设计复制了 I2 的"无 scope = 无限 scope"缺陷 → **必须打回**。

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-design.md`（**评审对象**，83 KB）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（1011 行，45 条 BDD + §7 的 Q1–Q16 + §4 同类扫描 + §5 D4 原料）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P0-brief.md`（641 行，A1–A13 / C1–C32 / R1–R8 / §8.1.1）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-review.md`（P1 复审报告）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-progress.md`（architect 的 minimal_validation 记录，含实际命令与输出）
- `{project_root}/AGENTS.md`、`{project_root}/DESIGN.md`、`{AGATE_WORKSPACE}/agents/project.md`
- `{agate_root}/phase-cards/P2-design.md`、`{agate_root}/rules/review-mapping.md`
- 源码按需（验证设计落点真实性）：`backend/peekview/auth.py`、`api/_shared.py`、`main.py`、`services/entry_service.py`、`models.py`、`frontend-v3/src/router.ts`、`packages/mcp-server/src/*`

### 产出文件字段

`FILE={AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-review.md agate-md-field-set --list` 查字段后逐个 `set`。
Header 值（主 Agent 已定）：
```
phase: P2
task_id: TPV0107
type: review
parent: P2-design.md
trace_id: TPV0107-P2-review-eng-20261129
status: draft        # 完成后改 approved / rejected
created: 2026-11-29
agent: plan-eng-review
```
</dispatch_guide>

<!-- AGATE_CARD_START -->
## 当前阶段卡片：P2

路径：phase-cards/P2-design.md
---
# P2 — 方案设计

> 当前状态：[首次 / 重试 #N / 裁剪跳阶]
> 裁剪跳阶 → P2 不可裁剪。design_trivial / follows_existing_pattern 可简化（1 个候选方案），不可省略。

## 如果是首次进入本阶段

1. 派发 architect subagent → 产出 P2-design.md
   1.1 写 P2-dispatch-context-architect.md（派发指引：目标/约束/上游关联/输入文件 + 客观查证信息）
2. 按 C8 映射表派评审（见下方）
3. 评审通过 → P2-review.md status: approved
4. 预跑 check-gate.py P2（脚本化检查）
5. git add {AGATE_WORKSPACE}/tasks/{Txxx}/（含 .state.yaml + 产出文件，若 .gitignore 忽略需 git add -f）
   ⚠️ 此时 .state.yaml 的 phase 保持 P2，不要提前写 P3——phase = 本 commit 的产出阶段。
   推进（`agate-next`）亦**不预写**下一阶段（TAG0042 批 1）：它只输出「下一阶段建议」并记
   `state_transition` 证据，phase 由 P3 产出 commit 时写入。
6. git commit -m "wf({Txxx}-P2): {摘要}"（phase=P2，P2 产出含 P2-design.md + P2-review.md）
7. P2 commit 完成后进入 P3：**phase 推进 P3 随 P3 产出 commit 一起**（P3-test-cases.md 就绪后），不是单独 phase commit

## 如果是重试

确认上一轮失败原因（方案选择有误 / 候选方案不足 / 评审 rejected）
→ 读 agate/rules/state-transitions.md 确认 retry 上限（P2 MAX=3）

## 前置条件

- [ ] P1-requirements.md 含 domains / risk_level / phases 声明
- [ ] P0-brief.md env_constraints 可查阅
- [ ] 若项目存在 `{AGATE_WORKSPACE}/decisions/`，已读取其中既有决策（见下节「项目侧架构决策」）

## 项目侧架构决策（decisions/，TAG0036）

项目内**跨任务的架构决策**（影响不止本任务、后续任务也会依赖的取舍）落在 `{AGATE_WORKSPACE}/decisions/`，与协议自身的 `adr.md`（agate 协议层决策）分开。具体文件名与模板不作规定，由项目自定。

- **P2 开始前读取既有决策**：写候选方案之前先读 `decisions/` 下的既有决策，方案不得在不知情的情况下与之冲突；有冲突时在 P2-design.md 说明取舍。
- **写入时机**：P2 定稿后，若方案含新的跨任务架构决策，将其写入 `{AGATE_WORKSPACE}/decisions/`（P7 一致性检查阶段亦可核对）。
- **前提被证伪时就地标注**：发现某条既有决策的前提已被后续变更证伪，在该条决策原处标注「已过时 + 被什么取代」，**不删除**（保留决策史）。
- 这是读取与登记的约定，不由 gate 校验，也不设自动过期机制。

## 派发

- **角色**：architect（`{agate_root}/assets/execution-roles/architect.md`）
- **输入**：P1-requirements.md + P0-brief.md
- **输出**：P2-design.md
- **派发 prompt 追加**：

```
## P2 最小验证
方案设计前，先用最小验证确认关键假设（10 行 HTML 测试页 / curl 请求 / 20 行脚本）。
验证结果写入 P2-design.md 的 minimal_validation 字段。
- 方案依赖浏览器行为/安全模型/外部系统行为 → 必须做最小验证
- 纯代码逻辑 → 须在 minimal_validation 字段声明 `纯代码逻辑，无外部系统依赖`（须写明依赖了哪些内部函数/数据转换）
```

## 产出规格

P2-design.md 必须包含：
- **候选方案 ≥2** + 权衡 + 选择理由（design_trivial / follows_existing_pattern 时可只写 1 个，见下方）
- **`candidate_count: N` 必填**：本方案候选方案数（≥2，design_trivial/follows_existing_pattern 时可 1），gate 按此字段校验，不再解析标题。你写几个候选就填几个，与正文一致。
- **四字段**：`packages:` `domains:` `ui_affected:` `gate_commands:`
- **files_to_read**：实现时需要参考的文件清单（控制 P4 implementer 上下文）
- **env_constraints**：确认/细化 P0-brief 的环境约束
- **minimal_validation**：验证结果 或 声明"纯代码逻辑，无外部系统依赖"（声明时须附理由）

`candidate_count`/`packages`/`domains`/`ui_affected` 写在文件头 **frontmatter**（`---` 分隔块），
不写正文；`gate_commands:`/`files_to_read:`/`env_constraints:`/`minimal_validation:` 留正文。
**可直接复制的完整样例**：
```yaml
---
phase: P2
task_id: TAG0001           # 替换为实际任务编号
type: design
parent: P1-requirements.md
trace_id: T001-P2-20260101 # {task_id}-P2-{YYYYMMDD}
status: draft
created: 2026-01-01
agent: architect
# ── v2.0 机器字段 ──
candidate_count: 2                # int ≥1，必填
packages: [pkg-a]                 # list，必填
domains: [backend, cli]           # list，必填
ui_affected: false                # bool，必填
ui_design_section: true           # bool，可选（presence 语义：ui_affected: true 时声明已含 UI 设计节）
# ── TAG0050 批 F 结构化 UI 维度（非 legacy 任务，ui_affected: true 时）──
# ui_design:
#   shape: layout               # 必填维度由快照 shape_dimensions 决定（layout→布局/交互/视觉）
#   dimensions:
#     布局: {status: covered}
#     交互: {status: na, reason: "本任务无交互"}   # status: na 必须带 reason
#     视觉: {status: covered}
---
```

**UI 设计节（`ui_affected: true` 时必含，P2 gate 校验）：** `ui_affected: true` 的 P2-design.md
正文必须包含 `## UI 设计` 节，节内含**渲染形态声明**（`渲染形态:` 声明行，复用 P1 frontmatter
`ui_render_shape` 的规范形态值 + 中文注释，gate 按规范化值比对校验 P1-P2 一致；无 P1 声明时按
布局型默认）+ **维度选择**（`适用维度:` 声明行）+ **按形态适配的 checklist**（常规布局型 =
布局/交互/视觉三类；渲染组件/时序特效型 = 渲染正确性/动效时序等适用维度 checklist；不适用的维度
显式声明"维度不适用"）。缺 UI 设计节 / 缺形态声明 / 缺按形态 checklist / P1-P2 形态声明不一致 →
P2 gate exit 1。结构规格见 `assets/execution-roles/architect.md`「UI 设计节」节（由 architect
兼任产出，不新增 designer 角色）。

**骨架产出（`project_phase: bootstrap` 时必含，P2 gate 校验）：** P1-requirements.md frontmatter
声明 `project_phase: bootstrap`（0→1 新项目；缺省 `established` 不触发）的任务，P2 architect 除
P2-design.md 外，还须在 task 目录下产出 `P2-skeleton.md`（须含 `## 骨架声明` 标题）。骨架内容以
「候选目录集合 + 项目侧声明」的参数化形式表达（不写死具体语言/框架目录名），模板见
`assets/templates/skeleton-template.md`，结构规格见 `assets/execution-roles/architect.md`
「骨架设计职责」节（由 architect 兼任产出，不新增专属角色）。`project_phase` 字段缺失或非
`bootstrap` 时不检查（向后兼容，行为与改动前一致）。

候选方案简化（须附理由，无理由视为无效声明，要求 ≥2 候选方案）：
- `design_trivial: true` + 理由（为什么 trivial）→ 可只写 1 个候选方案（P2 仍不可省略）
- `follows_existing_pattern: [src/foo.py]`（列出参照文件路径）→ 可只写 1 个候选方案，参照已有模式（P2 仍不可省略）

## dispatch_plan 机器字段（可选，TAG0014）

> 本字段是 P2 对**后续阶段编排方案**的机器声明（评估 + 编排模式，见 dispatch-protocol「派发编排机制」），由 architect 在"批次设计"节（execution-roles/architect.md）产出，P2 gate 校验其合法性。

方案含多个独立子任务（多包/多模块/high 复杂度）时，P2-design.md frontmatter 应声明 `dispatch_plan:`（单行 flow YAML，与 candidate_count 同级，**不入 frontmatter-check schema**，缺省不校验）：

```yaml
# ── v2.0 派发编排字段（可选）──
dispatch_plan: {mode: static-batch, parallel_limit: 3, batches: [{id: pkg-a, complexity: medium}, {id: pkg-b, complexity: low}]}
```

字段契约（gate 校验口径）：
- `mode` ∈ {single, static-batch, parallel, recon-then-split, serial}——编排模式（单发/静态拆批/并行/先理解后拆/串行链）
- `parallel_limit` 可选，≥1 整数——并行上限（缺省 3）
- `batches` 可选——mode ∈ {static-batch, parallel} 时每批须含 `id` + `complexity` ∈ {low, medium, high}；批数 ≤ parallel_limit
- 缺字段 / frontmatter 坏 YAML（字段不可读）→ P2 gate 跳过校验（向后兼容，不误拦）；**字段存在但值非合法 JSON / 解析结果非对象 → P2 gate ERROR + exit 1**（RM-AG0090 / DEBT0043 修复 fail-open——原实现两种情形都 `return None`，与调用点「None=无错误」语义重合而静默放行）

### batches[] 可选键：tests_filter / output 与批切分判据（TAG0036）

> 本小节是 `tests_filter` / `output` 写法的**权威定义**（architect 角色文件只写"如何选"并引用本节，不复述契约）。两个键都嵌套在 `dispatch_plan.batches[]` 内，不新增 frontmatter 顶层键。

`batches[]` 的每一批除 `id` + `complexity` 外，可再声明两个**可选**键（`tests_filter` 与 `output`）：

```yaml
dispatch_plan: {mode: static-batch, parallel_limit: 3, batches: [{id: order-cancel, complexity: medium, tests_filter: "python -m pytest tests/unit/test_order_cancel.py -q", output: [src/order/cancel.py, src/order/api.py]}, {id: order-refund, complexity: low}]}
```

- **`tests_filter`（可选）**：该批**绿灯确认**用的测试命令，写在 P2-design.md 的 frontmatter，值须用**双引号**包裹（值内含引号/空格的 node id 同理保持双引号可解析）。**只覆盖该批交付面**的测试，**禁止全量**套件、不含后续批才交付的测试——全量回归属 `gate_commands.P5`，不属批级过滤。**缺省**（不写）时 gate 行为不变，该批只是不产生批级证据，不会被拦截。
- **平台中立**：`tests_filter` 示例写 `python -m pytest …` 形态，不裸 `python3`（不同平台解释器名不同，Windows 无 `make`/`python3`）；实际解释器名以本项目 `AGATE_PYTHON` / `probe_python` 探测为准，示例仅示意。
- **`expected_red` 声明位置**：该批确有设计上应红的测试（属后续批交付面，但已落在本批 `tests_filter` 命中范围内）时，由运行者在证据日志 `P4-evidence/{batch}.log` 的 `expected_red` 键里声明，不写进 P2-design.md。`{batch}` 即该批的 `id`，须匹配 `[A-Za-z0-9._-]+`（filename-safe，不含空格、斜杠、`..`），因为它直接拼成证据文件名。
- **`output`（可选）**：该批预期改动的文件路径列表（如上例）。**仅供** `check-mvwu.py --observe` 做 boundary / commit 形态比对时读取，**不新增 gate 校验**——缺省、写错都不影响任何阶段 gate；`agate-frontmatter-check.py` 与 `check-structure-consistency.py` 均不因这两个键而改动（嵌套键，不触碰顶层白名单）。

  > **深度豁免说明（DEBT0068）**：`dispatch_plan`（含 `batches[].output`，嵌套深度 4）**不受** `agate-frontmatter-check.py::MAX_DEPTH=3` 约束——该键是**不入 checker schema** 的机器字段，其结构校验走 `agate-md-field-get dispatch_plan` + `json.loads`（P2 gate）。故 checker 对 `dispatch_plan` **单键**豁免深度上限；其余字段的深度校验不变。

**批切分判据**（写 `batches[]` 时按以下三条判断怎么切；三条均是判据式引导，不是 gate 规则；`Walking Skeleton` 见判据一）：

1. **判据一：Tracer Bullet（曳光弹）**——触发条件：任务含 ≥2 个批，且存在可端到端验证的关键路径。此时首个批应为该路径的端到端最小打通，其 `tests_filter` 覆盖该路径的**冒烟**级验证（"路径确实通"），而不是该批的完整单元测试。目的：在投入全部实现之前先取得"管道确实通"的反馈。**与 P3 红灯批的边界**：tracer bullet 只是**首个批的切法**，不替代 P3 完整红灯批（任务级红灯基线仍由 `gate_commands.P3` 承担），后续批仍按常规批级验证走。`Walking Skeleton` 中"骨架先跑通"的部分**吸收**进本判据；其自动化部署/CI 配置部分**拒绝**（技术栈中立，见 `adr.md` ADR-003）。这**不是**既有 `P2-skeleton.md`「骨架声明」（`project_phase: bootstrap` 的目录布局声明）——二者是不同机制，本判据不新增字段、gate 或模板文件。
2. **判据二：Vertical Slice（垂直切片）**——批 / 包**优先按业务能力切**：一个批 = 一条端到端可交付的能力，而不是一个技术层。判据式自检：批 `id` 应能回答"这个批交付了什么能力"，而不是"动了哪层代码"。若必须按技术层切，须在 P2-design.md **写明理由**（不禁止、也没有任何 gate 拦截）。与判据一的关系：端到端批天然是垂直切片，二者是同一决策的两个面。
3. **判据三：Architecture Fitness Functions（架构适应度）**——`gate_commands` 除功能测试外，还应为本任务涉及的架构约束配置适应度检查，见下方「gate_commands 声明」节的「架构适应度检查」小节。

## 影响面梳理（强制节）

**写候选方案之前**先做影响面梳理——方案的取舍取决于它牵动多大面，先设计再补影响面等于反过来给方案找理由。P0 卡片的「同类/影响面预判」给量级、P1 卡片的「同类扫描」给清单，P2 在这两者基础上做**候选方案级**的影响域分析，三处同源、逐级细化，不重复劳动。

P2-design.md 正文必须含影响面梳理节，覆盖三部分：

1. **改什么（Modify）**：逐文件/逐模块列出改动点 + 关联 BDD 编号；改动落点必须落到"哪个文件的哪个小节/函数"，不写"相关代码"这种模糊表述
2. **不改什么（Not Modify）**：显式列出**看起来该改但决定不改**的文件/范围 + 理由。这一栏比"改什么"更容易漏，也是 P4 implementer 判断范围边界的依据（避免"顺手改进"）
3. **风险在哪（Risk）**：每条风险配一条缓解措施；跨模块引用、双源同步（权威源 + 副本）、schema 变更、并发/资源竞争是高频风险项

梳理动作要有客观证据：grep/rg 命中清单、读过的消费方代码、既有 gate 脚本的校验口径——不是凭印象列。P1 已声明 `follows_existing_pattern` 的任务同样要做（沿用既有模式不等于影响面为零）。

4. **登记面（新增/改名 `agate/scripts/` 下文件时必填）**：按 `agate/scripts/README.md`「新增脚本登记面」节逐项判定，并**实测**（把文件真放进仓库跑一遍），不凭推理。该节已区分**机械门禁**与**团队约定**：真门禁只有 ① **CHECK 9 覆盖**与 ② **SG.6**（两处共用同一判据 `uncovered_gate_scripts()`），其余为约定——**不要**按旧印象把观测型脚本硬塞进锚点表。**③ `CHECK 10`（协议文档脚本名引用漂移）方向相反，不是新增脚本的登记面**——它只报「协议文档引用了**不存在**的脚本」，新增脚本文件本身不触发，**改名/退役**脚本时才要看。三处点名齐（CHECK 9 / SG.6 / CHECK 10）才算法定结论完整。实测结论写进影响面梳理节（"实际哪一处变红/告警"）。

> **为什么强调"实测"**：TAG0036 M18 是本仓库的实证——P1 同类扫描凭推理判"本次不处理"，直到 P2 评审实跑才由绿转红。同类扫描没有强制实测时，这个坑会重复出现（DEBT0046 登记的直接动因）。

## gate_commands 声明

gate_commands 在 P2 固化，后续阶段按此执行。

> **写入工具（别手写正文块）**：`agate-md-field-set-gate-commands.py FILE <yaml块或@文件路径>` ——
> 写入 P2-design.md **正文**的 `gate_commands` 多行 YAML 块，逐 key 用
> `agate_common.is_legal_gate_key()` 校验（与 `check-gate.py::_reconcile_p2_fields` **同一函数**，
> 非重写）。`gate_commands` 是**正文**（非 frontmatter），故不归 `agate-md-field-set.py`（它只写
> frontmatter 字段）——两个工具分工不同，都需要时分别调用。

```yaml
gate_commands:
  P3: "pytest"                  # 可选：测试运行器（verbose 输出，供 check-tdd-red.py 自动读取）
  P5: "pytest -q --tb=no"       # 紧凑输出模式
  P5_e2e: "playwright test --reporter=line tests/e2e/"  # ui_affected: true 时必填
  P5_timeout_seconds: 120       # 可选：该 key 命令的预期耗时上限（秒），见下方字段规则
  P5_e2e_timeout_seconds: 300   # 可选：per-key 声明，不同命令类型各自取档
```

### 命令值写法约束（引号与通配 pathspec）

`gate_commands` 的值是**交给 shell 执行的一条命令字符串**，两条写法约束（RM-AG0092 / DEBT0047，均来自实测）——**① 为建议（读取器已容错），② 为硬约束**：

1. **含引号的值建议整体加引号**：值内含单/双引号（如 `pytest -k 'foo'`）时，**建议**用**同种引号整体包裹**该值（如 `P5: "pytest -k 'foo'"`）——这是安全惯例（**非硬需求**：读取器已能正确处理含引号但不包裹的值；含空格的值本就不需要引号，实测 `P5: pytest -q --tb=no` 读回正确）。读取器（`agate-read-p5-commands.py`）只剥**成对**的首尾引号——首尾同种才剥除，**不成对则原样保留**（读取器从不吞引号）；故请确保引号成对或整体包裹。（本约束的由来：旧读取器曾**各自**剥首尾引号，把**成对**值 `"pytest -k 'foo'"` 读成 `pytest -k 'foo`，致命令语法破损。）
2. **未加引号的通配 pathspec 会被 shell 先展开**：命令里的通配路径（如 `git add *.py` / `git rm docs/*.md`）在值未加引号时，会由 shell 先行展开为匹配到的文件名列表——对「删除」类变更（`git rm` / `git clean`）尤其危险：当前工作区无匹配文件时通配符可能展开为空，导致**应删除的文件漏检**。须对通配符**反斜杠转义**（如 `git rm docs/\*.md`）或**给通配符部分加引号**（如 `git rm "docs/*.md"`——注意是**通配符所在的那一段**加引号，**不是**整条命令值加引号；`"git rm docs/*.md"` 整值引号会让 shell 把整串当一个命令名 ⇒ exit 127），把展开交给命令自身。

### `{key}_timeout_seconds` 字段规则

`timeout_seconds` 是 `gate_commands` 块内的**可选声明性字段**，用来给每条 gate 命令声明"预期耗时上限"，供跑命令的一方（主 Agent / subagent）据此设置 shell 层超时。四点规则：

1. **排除 P3**：`gate_commands.P3` 继续走既有 `AGATE_TDD_TIMEOUT` 环境变量机制（默认 120s，由 `agate_common.py` 的 `run_test_with_formatter()` 消费、`check-tdd-red.py` 读取，exit 124 → 超时 JSON，区分 A/B 类错误）。`timeout_seconds` **只服务 P5 / P6 / 其他非 P3 key**，不覆盖 P3。两层不合并：P3 层是运行时代码真实消费的超时，`timeout_seconds` 是给人和 subagent 读的静态声明
2. **per-key 声明**：写成 `{key}_timeout_seconds`（如 `P5_timeout_seconds` / `P5_e2e_timeout_seconds`），每条 key 各自声明，**不设整体共享默认**——单元测试与 E2E 的耗时差 2.5 倍以上，共享一个值起不到分类阈值的作用。命名与既有 `{key}_formatter` / `{key}_e2e` 的 per-key 惯例一致
3. **三档默认基准表**（**建议档位，需按命令类型手动声明，不是自动推断**——没有任何代码去"猜"命令属于哪一类）：

   | 命令类型 | 建议档位 | 依据 |
   |---------|---------|------|
   | 单元测试类（pytest / vitest 等） | 120s | 与 `AGATE_TDD_TIMEOUT` 默认值对齐，同类命令的既有锚点 |
   | E2E 类（Playwright / CDP） | 300s | 覆盖页面加载 + 多步操作；比脚本内部硬超时（HARD 90s/180s）更大——外层命令级预期时长必须留够内层完整走完的余量 |
   | 构建类（编译 / 安装依赖 / 打包） | 600s | 覆盖 `npm install` / 编译等长操作。宁可档位定高，也不要让长命令被误判失败（TPV0093 教训：`make test-quick` 挂 188 分钟） |

4. **向后兼容**：缺字段 → 行为等同现状（沿用 `dispatch_plan` 的"缺字段 / frontmatter 坏 YAML → gate 跳过校验；字段存在但值非合法 JSON → ERROR"口径），不新增强制阻断，老任务无需回填

与运行时超时纪律的关系：本字段是**静态声明**（层级 1），subagent 执行命令时真正去设 shell timeout 的是**层级 4** 的「命令超时兜底」（取值 = 预期耗时 ×1.5；本字段已声明时"预期耗时"直接取该值）。四层超时机制的完整分层见 dispatch-protocol.md「命令超时兜底与既有超时机制的分层关系」。

### env_constraints 与 gate_commands 的边界（不等价）

`env_constraints` 是**声明性字段**——它只做信息确认/注入（写清楚环境约束是什么，供 P4/P8 读取参考），本身不会被自动执行，也没有任何 gate 脚本会去校验 `env_constraints` 里写的条件是否真的成立。真正被执行的机制是 `gate_commands`：P5/P6 只会去跑 `gate_commands` 里声明的命令，不会去"执行" `env_constraints` 的内容。二者不等价，不能互相替代。

**因此**：任何需要被强制执行的约束，必须落到 `gate_commands`（有命令可跑、有 exit code 可判定），或者落到 P4/P8 阶段卡片里的明确 checklist 条目（有人工自查动作可执行）。只写进 `env_constraints` 而不落 `gate_commands`/checklist 的约束，等于没有强制力——architect 设计时若发现某条环境约束必须被强制执行，不要止步于写进 `env_constraints`。

### 架构适应度检查（Fitness Functions，TAG0036）

这是批切分判据三（Architecture Fitness Functions，判据一、二见「dispatch_plan 机器字段」节）：`gate_commands` 除功能测试外，**应为本任务涉及的架构约束**再配置适应度检查——把"架构约束不被破坏"变成有 exit code 的命令，而不是只靠评审目测。示例维度（取与本任务相关的至少几项即可，不必全配）：

- **依赖方向**：低层模块不得反向依赖高层模块
- **分层边界**：跨层调用只走约定的接口，不穿层
- **循环依赖**：模块 / 包之间无环
- **公共 API 稳定性**：对外暴露的接口签名不被无意改动

约束：

- **agate 不规定具体工具**——用什么工具做这些检查由项目自选；命令仍经 `gate_commands` 注入（独立 key，遵守下方「`--strict` 反模式」的一 key 一命令规则），P5 照常执行。
- 只要求"该维度存在"：本任务涉及某条架构约束时，对应检查应在 `gate_commands` 里有位置；不要求覆盖所有维度，也不由 gate 校验其存在。
- 项目判定本任务无架构约束时，在 P2-design.md 写明"本任务无架构适应度检查"即可，不强制。

### `--strict` 反模式：不要放进 `&&` 链路中间

`gate_commands` 的每个 key 声明的是**一条完整命令**，若把多个校验命令用 `&&` 拼接成一条命令串塞进同一个 key，会有短路问题——只要前一个命令非零退出，后面的命令（包括 `--strict` 校验）根本不会跑，看似"全部声明了"，实际后半段从未被执行过，问题被掩盖。

**反例（不要这样写）**：
```yaml
gate_commands:
  P5: "pytest -q --tb=no && check-protocol-consistency.py --strict && shellcheck scripts/*.sh"
```
上面这条命令一旦 `pytest` 失败就短路退出，`--strict` 校验和 `shellcheck` 都不会执行，历史上 TAG0004 等任务已经在这类写法上吃过亏。

**正确做法**：把每个校验拆成独立的 key 分别声明，各自独立跑、独立记录 pass/fail，不共享短路关系：
```yaml
gate_commands:
  P5: "pytest -q --tb=no"
  P5_consistency: "check-protocol-consistency.py --strict-errors-only"
  P5_shellcheck: "shellcheck scripts/*.sh"
```
`--strict-errors-only`（仅 ERROR 判失败）适合日常任务默认使用；`--strict`（WARNING-only 也判失败）保留给专门做 WARNING 债务清理的任务主动选用。

### `P3_xxx` 禁止声明（P2 卡禁令，BDD-6）

`gate_commands` 的测试命令键只允许裸 `P3`（`check-tdd-red.py` 只收集精确键
`key == "P3"`）。禁止声明 `P3_xxx` 检测键：旧解析器曾用 `startswith("P3")`
静默收集辅助键，致 TDD 误执行非测试命令。白名单后缀清单（不收集为检测命令）：
`_formatter` / `_timeout_seconds`（元键，`is_gate_meta_key` 豁免）+ `_e2e`
（E2E 形态，P5_e2e 消费，P3 永不收集）+ 历史 `_js` / `_html`（已退役，
不得复用为检测键；未来多栈回归走协议修订登记收集后缀，不走静默收集）。

### CHECK / 扫描面上线流程（DEBT0025：先全量扫描存量）

`check-platform-assumptions.py` 新增 CHECK / 扫描面上线时，先全量扫描存量
测试树登记命中清单，有命中先登记再启用常驻阻断，避免存量命中阻断正常开发。

## 评审派发（C8 机械映射）

按 P1 声明的 domains + risk_level 机械映射评审：

| domain | risk_level | 必须派的评审 |
|--------|------------|------------|
| backend | 任意 | plan-eng-review（P2 方案评审） |
| frontend | 任意 | plan-design-review |
| 任意 | high | plan-eng-review（硬规则，必须派独立 subagent） |
| 任意 | full（tier=full 或声明 ceremony: full）| plan-eng-review（硬规则，必须派独立 subagent）+ cso（security 域）+ P7 不可裁 |
| P1-requirements.md 含 [NEED_CONFIRM] 且涉及业务方向 | 任意 | plan-ceo-review |

> **去重说明**：同一任务命中多行且触发同一评审角色时，去重只派发一次（如 backend + high 均命中 plan-eng-review，只派 1 个 plan-eng-review，不重复派发）。

多个评审角色 `专家组并行` → 组长汇总 → P2-review.md（status: approved / rejected）。
详见 `agate/rules/review-mapping.md`。

**并行派发**（多个评审角色时）：
1. 同时派发所有触发的评审 subagent（每个一个 task 调用）
   > **操作方式**：在一个 assistant 消息中连续发起多个 task 工具调用（每个评审角色一个）。
   > 不要等前一个 task 返回再发下一个——那是串行，不是并行。
   > 平台会并行执行多个 task，全部返回后再进入下一步（派发组长汇总）。
2. 每个评审 subagent 各写一个 dispatch-context + 各自产出文件（示例非穷举，按 C8 映射表触发）：
   - plan-eng-review → P2-review-eng.md
   - plan-design-review → P2-review-design.md
   - plan-ceo-review → P2-review-ceo.md
   - cso → P2-review-cso.md
3. 所有评审返回后，派发组长汇总 subagent（角色：review + 指定为「专家组组长」）
4. 组长输入：所有评审文件路径
5. 组长产出：P2-review.md（统一 status: approved / rejected）。**组长 subagent 产出的 P2-review.md 的 Header agent 字段必须是组长角色名（非 main）——check-gate.py P2 硬拦截 agent=main 的 approved**
6. 组长规则：
   - 不发表新意见，只汇总
   - 任何专家标 BLOCKER → status: rejected
   - 多位专家分歧 → 标「专家组分歧」交人工
   - 全票无 BLOCKER → status: approved

**单评审角色时**：直接派发，无需组长汇总，产出直接写 P2-review.md。

review 不通过 → architect 修改方案 → 再 review → … → approved（⑩迭代循环，review 和 gate 重试共享 retry 预算）

**UI 测试选择器**：涉及前端时，P2 design 建议声明 UI 组件的稳定测试标识清单（如 `data-testid`，而非 class 命名）。P3 test-designer 用稳定标识定位元素，P4 implementer 按清单实现--class 命名可重构，稳定标识不变。具体方案由 P2 architect 决定。

## gate 规则

```bash
check-gate.py P2 $TASK_DIR
```

- 候选方案数 ≥2（design_trivial / follows_existing_pattern 时可只写 1 个）
- P2-review.md 存在且 status: approved（agent≠main）— 不存在 → gate exit 1
- 四字段齐全（packages/domains/ui_affected/gate_commands）
- gate_commands.P3 可选（非 pytest 项目建议声明，供 check-tdd-red.py 自动读取测试运行器）
- 候选方案 ≥2 时含权衡/选择理由

## 推进条件（全部满足才写 phase: P3）

- [ ] P2-design.md 候选方案 ≥2（或 design_trivial/follows_existing_pattern 须附理由时可只写 1 个）+ 四字段齐全
- [ ] 含「影响面梳理」节（改什么 / 不改什么 / 风险在哪 三部分齐全，且写在候选方案之前）
- [ ] P2-review.md 存在且 status: approved（agent≠main）
- [ ] gate_commands.P5_e2e 已声明（ui_affected: true 时）

## 常见错误

1. **忘了最小验证**：方案依赖外部系统行为（API MIME 类型、浏览器 CSP 等）但直接假设前提成立 → 到 P6 才发现不可行。跑一个 curl / 10 行 HTML 就能 5 分钟发现
2. **gate_commands.P5 只列单元测试**：UI 任务时缺少 P5_e2e → P5 不会跑端到端验证
3. **files_to_read 列太多文件**：把所有相关文件都列上 → P4 implementer 上下文爆炸。只列确实需要参考的
4. **忘了派评审**：按 C8 映射机械执行，不靠"觉得不需要"
5. **gate 不过 ≠ 你失败了**：红灯指向工作/设计的问题，不指向你。正确动作是诊断→退回/重试/PAUSED，不是修改产出让它变绿。

## 下游影响

- P4 依赖 files_to_read 导航代码阅读范围
- P5 依赖 gate_commands 执行验证命令
- P6 依赖 ui_affected 判断是否需要 vision-helper
- gate_commands 在 P2 固化后 P4-P6 不能改——设计阶段是声明验证契约的唯一窗口

> 完成 → 读 phase-cards/P3-tdd.md
<!-- AGATE_CARD_END -->

<objective_info>
## 环境状态（主 Agent 实测）

- `peekview=0.28.0` / `mcp_server=0.12.0`；HEAD 含 P1 提交 `f7204b18`
- 测试基线（主 Agent 亲跑）：`make test-quick` = **1223 passed, 3 skipped, 0 failed**（exit 0，33s）；前端 `make test-frontend`、MCP `make test-mcp-unit` 未由主 Agent 亲跑
- 生产 `:8080` / `~/.peekview/` / pipx **不得触碰**；调试 `make debug`（`:8888`）
- Chrome CDP `localhost:18800` 可达（Chrome/158.0.8127.37），但 `make debug-test` 需 `:8888` 在线——**当前未必在线**

## 主 Agent 本轮已验证的 P2 门槛（可复核）

| 检查 | 结果 |
|---|---|
| `check-frontmatter.py P2-design.md` | exit **0** |
| frontmatter 四字段 | `candidate_count: 3` / `packages: [peekview, mcp_server, frontend-v3, docs]` / `domains: [backend, frontend, mcp, security]` / `ui_affected: true` |
| `## UI 设计` 节 | 存在（`:736`），含渲染形态 `layout` + 三维度 + 布局/交互/视觉 checklist 全 `[x]` |
| `gate_commands` | 8 个 key（P3/P5/P5_frontend/P5_mcp/P5_e2e/P5_lint/P5_typecheck + 各自 `_timeout_seconds`），全部引用 Makefile target，`P5_e2e` 已声明 |
| Q1–Q16 提及次数 | Q1:7 Q2:6 Q3:2 Q4:3 Q5:1 Q6:1 Q7:2 Q8:3 Q9:2 Q10:1 Q11:1 Q12:2 Q13:1 Q14:4 Q15:8 Q16:12 —— **全部有提及**；全文"待定/TBD"仅 2 处，且都是「本文件无待定」的声明本身 |
| `check-gate.py P2` | exit 1，唯一原因 `P2-review.md 不存在`（即你的产出） |
| `dispatch_plan` | `mode: static-batch`, `parallel_limit: 4`, 4 个 batch（`b1-credential-typing` medium / `b2-access-decision` high / …），各带 `tests_filter` + `output` |

## 未验证断言（主 Agent 派发时未验证，你若据此下结论须自行核实）

1. **设计对 P0/P1 的一处口径推翻**：设计称「MCP SDK 1.29.0 提供 Express 系 AS 路由骨架 + 完整 `OAuthServerProvider` 接口 + `.well-known` 内置，远不止"含 auth"；缺的是 provider 实现；但只能在 Node 进程内生效，故不能作为 PeekView（Python）的 AS」。主 Agent **未复核**该说法（未查 SDK 源码/文档）。这直接决定候选方案 C 被排除的理由是否成立——**请自己验证**（`packages/mcp-server/node_modules/@modelcontextprotocol/sdk/` 下找 `server/auth/`）。
2. **authlib 的事实**：P0 §8.1.1 称「AS 侧 integrations 只有 flask_oauth2/django_oauth2，无 starlette/fastapi；`rfc6749` 核心与框架无关；Flask 集成层 165 行」——主 Agent **未独立复核**。设计若据此选型，请核实其是否真的验证过（看 `P2-progress.md` 的 minimal_validation 记录）。
3. **设计的 5 项 minimal_validation 是否都是真跑**：主 Agent 读了 `P2-progress.md` 尾部（AS 表 FK 的 PRAGMA 实跑、E2E 基建实况），看起来有真实命令与输出；**未逐项复核其余 3 项**。
4. **`allow_local` 旁路在生产是否生效**：主 Agent 核实 `~/.peekview/config.yaml` 的 `server` 块只有 `base_url`/`port`（未设 `api_key`），据此推断旁路生效；**未验证**生产是否通过 env 或 systemd 注入（`systemctl cat peekview` 无输出）。
5. **`scripts/probe-runtime-baseline.py` 的 ruff 合规性**：复审实测 4 处 SIM115；`scripts/` 不在 `make lint` 门面（`Makefile:193` 只扫 `peekview/` `tests/`）。若你在评审中建议把 `scripts/` 纳入 lint 面，注意这 4 处会变红。
</objective_info>
