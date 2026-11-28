---
phase: P1
generated_by: 主 Agent
task_id: TPV0107
role: analyst
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令，不是参考信息。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

产出 `P1-requirements.md`：把 P0-brief 的 **C1–C32 完成条件**（第六节）+ **W1–W6 工作领域**（5.1）+ **D1/D4/8.3 已定决策**（第八节）转成**可二值判定**的需求基线，含 BDD 验收条件、隐含需求、同类扫描、裁剪声明与 frontmatter 机器字段。

**你的第一个实质动作不是设计，而是 S0 现状确认**（复核 A1–A13 + 重跑 3.3/3.4 的实测表）。P0 提供了起点，不提供结论——P0 自己写明「S0 需独立复核」。

### 约束

1. **P0 已定决策不得推翻**：D1（AS 逻辑独立、部署内置，三条可判定含义见 brief 8.1.1）、D4（最小 Scope、粗粒度，**粒度须由「58 API × 6 MCP 工具 × 风险」表推出，顺序不可颠倒**）、8.3 三条不变量 I1/I2/I3。D2–D3、D5–D12 **仍待 S1 收敛**，你**不得**在 P1 替它们拍板——P1 只定义"要回答什么"，不定义答案。唯一例外：若复核发现足以推翻 D1/D4 的实际技术约束，按 brief 8.5 写「证据 + 影响 + 替代方案」三件套，**标 `[NEED_CONFIRM]` 报告主 Agent**，不得自行扩大范围。

2. **BDD 判据必须可二值判定，且不得重犯 3.3 修正前的错误**：
   - C8 只能写成「**在需要凭证才能成功的路径上**，无效凭证必须给出可区分的认证失败信号」。**严禁**写成「所有端点无效凭证一律报错」——那会破坏匿名访问与私有资源的 404 防枚举设计（`entry_service.py:89-104` 注释 N8）。
   - C19 必须**覆盖 `Accept: application/json`**，不能只测 `Accept: */*`（P0 3.3 实测：两者响应不同）。
   - 凡涉及性能/延迟的（C22 撤销延迟），判据必须是「可测量的数值 + 测量方法」；若数值须 P2 才能定，写成**不依赖具体数值**的形式（如"测量脚本可用且报告给出实测值"），不要凭空写一个数。

3. **本任务是 `risk=high`**，涉及权限判定与凭证签发。`phases:` 必须为 P1–P8 全量（P1/P2/P4/P5/P6 不可裁是硬约束；P3/P7/P8 本任务也不得裁——有可单测行为、跨前后端+MCP 三端、有用户可见改动）。

4. **`judge.enabled: true` 已由主 Agent 写在 `.state.yaml`**，你不需要动它，但**不要删除**该块（P1 gate 机械校验）。

5. **`[NEED_CONFIRM]` 最小化**：真无方向的人定夺项才标。有倾向的标 `[SUGGEST: 推荐 X，理由 Y]` 并自行采纳（除非涉及破坏性变更/业务方向）。无待确认项时写 `[NO_NEED_CONFIRM]`。

6. **同类扫描（强制节，不得空白）**：P0 的 known_risks 已给出三条粗粒度预判，你须把清单做实——对关键符号全仓 grep，记录**命中数量 + 文件清单 + 逐条判定**（本次处理 / 不处理 + 理由）。至少覆盖：
   - `require_admin` —— 10 处引用的实际清单（P0 说的，请自己数）
   - `_looks_like_jwt` / `API_KEY_PREFIX` / `_is_global_api_key_auth` —— 凭证类型判别分散三处，新增第四类凭证时哪些点必须动
   - `get_current_user` —— 所有消费方
   - `can_read_entry` —— 所有 L4 判定点，以及**有哪些 service 自己散写了权限判断而不走它**
   - `is_admin` —— 全仓 L3 用法分布
   - `.well-known` —— 零命中需复核（新增路由须排在 `main.py` catch-all 之前）
   - `files[0]` 不适用于本任务，改为：MCP 侧 `client.ts` 的 token 转发点是否只有一处

7. **人工体验路径 BDD（强制）**：本任务有用户可见页面（前端需新增「已授权应用」管理视图 + OAuth 授权确认页，见 A13/A9）且内容受数据影响 → 必须追加「Given seed 数据 → 页面有内容」型 BDD，不得只用 fixture/单测替代。

8. **UX 类别 BDD + 形态声明（强制，domains 含 frontend）**：至少一条 UX 类别 BDD，标题后缀写类别（如 `#### BDD-NN: 交互行为：...`）；frontmatter 声明 `ui_render_shape`（本任务应为 `layout` —— 新增的是常规页面与弹窗，非渲染引擎/WebGL/Canvas，判定依据须在正文写明）与 `ui_ux_dimensions`。

9. **能力声明硬要求**：`capability_requirements` 必须含 vision 视觉能力条目（`need` 内含 `visual` 或 `vision` 字样），三态之一。缺失 → `check-gate.py P1` 的 `_gate_p1_vision_capability` 直接 exit 1。

10. **P0 时效性质疑（强制第一步）**：P0 立项于 2026-11-29，与本次启动同日。你仍须逐条核对 A1–A13 与 3.3/3.4 是否仍成立，并显式写「已核对 P0-brief 时效性，无漂移」或带具体漂移点的 `[P0_STALE: ...]`（空白不算做过）。

11. **不得掺入解决方案设计**：P1 定义"要解决什么"与"做完什么样算对"，不定义"怎么做"。出现具体库选型（authlib/Keycloak）、具体表结构、具体 scope 字符串（`docs:read` 之类）即越界——那些是 S1/P2 的产出。

12. **产出末尾用 `agate-md-field-set` 写 frontmatter**（先 `--list` 看清单），不要手写 frontmatter 块。`risk_level`/`phases`/`packages`/`domains` 必须写进 frontmatter（gate 读 frontmatter，不读正文散文）。

### 上游关联

- P0-brief 已完成：核心命题（L1–L4 四层，L2 空白是根本断层）、A1–A13 缺陷表、C1–C32 完成条件、W1–W6 领域、S0–S5 工作包、D1/D4/8.3 已定决策 + D2–D3/D5–D12 待收敛、R1–R8 风险、U1–U14 未验证断言。
- **用户已裁定 D1/D4**（2026-11-29），并给了变更门槛原话：「如果代码审计发现存在足以推翻这些选择的实际技术约束，应提供具体证据、影响和替代方案，再提出变更，而不是自行扩大建设范围。」
- 旧任务 TPV0105（已作废）的教训已吸收进 brief 11.4；TPV0106 已 git revert，编号不复用。**不要把 TPV0105 的架构假设当既有基础**。
- 主 Agent 本轮已重新实测 3.3/3.4 两张表与 58 个 API 计数，结论与 P0 一致（见 objective_info），**你可以直接复用，但仍须自己对 A1–A13 做逐条代码复核**。

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P0-brief.md`（主 Agent 任务简报，641 行，**必读全文**）
- `{project_root}/AGENTS.md`（项目约定：铁律、测试命令、环境隔离、agate 工作流）
- `{AGATE_WORKSPACE}/agents/project.md`（orchestrator 专属操作细节、gate 命令、测试基线）

源码（S0 复核用，按需读，带行号定位）：
- `backend/peekview/auth.py`（JWT 签发/解码、`get_current_user`、`require_auth`、`require_admin`、secret key）
- `backend/peekview/api/_shared.py`（`_looks_like_jwt` / `_is_global_api_key_auth`）
- `backend/peekview/models.py`（`User` / `ApiKey` / `Entry` / `Team` 字段级权限）
- `backend/peekview/services/entry_service.py`（`can_read_entry` L4 + N8 防枚举注释）
- `backend/peekview/services/apikey_service.py`（`verify_api_key` / `create_api_key`）
- `backend/peekview/main.py`（`FRONTEND_ROUTES`、`_prefers_json`、SPA catch-all）
- `backend/peekview/config.py`（`token_expire_days` / `allow_anonymous_create` / `api_key` / `secret_key`）
- `frontend-v3/src/router.ts`（11 条路由，无 `/login`，`/admin` 指向 `NotFoundView`）
- `frontend-v3/src/views/SettingsView.vue`（四个 tab：profile / security / apikeys / user-manager）
- `packages/mcp-server/src/server.ts`（`authenticate` 只查 `pv_` 前缀；`StreamableHTTPServerTransport`）
- `packages/mcp-server/src/client.ts`（token 原样转发）
- `packages/mcp-server/src/tools/index.ts`（6 个工具）

### 产出文件字段

用 `FILE={AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md agate-md-field-set --list` 查字段；逐个 `set` 写入。写入失败照错误提示修正，不要手写 frontmatter。

必须写到位的字段：`phase` `task_id` `type` `parent` `trace_id` `status` `created` `agent` `risk_level` `phases` `packages` `domains` `ceremony` `ui_render_shape` `ui_ux_dimensions` `capability_requirements`。

Header 值（主 Agent 已定，复制即可）：
```
phase: P1
task_id: TPV0107
type: problems
parent: P0-brief.md
trace_id: TPV0107-P1-20261129
status: draft
created: 2026-11-29
agent: analyst
```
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
## 环境状态（主 Agent 于 2026-11-29 实测）

- 项目版本：`peekview=0.28.0`，`mcp_server=0.12.0`（`VERSIONS.json` 与 `peekview.__version__` 一致）
- 工作树干净（`git status --porcelain` 无输出），HEAD = `e776bd3b`
- 后端 pytest 9.1.1 / ruff 0.15.18 / 前端 vue-tsc 5.9.3 / vitest 1.6.1 / MCP node_modules 就绪
- 生产服务 `:8080`、`~/.peekview/` **全程不得触碰**；调试用 `make debug`（`:8888` + `/tmp/peekview-debug/`）

## 关键查证结果（本轮实测，可复核）

### ① API 规模：**58** 个 path+method（openapi 实跑，非引用）

```
TOTAL 58
entries 16 / admin 9 / teams 8 / auth 7 / root 6 / apikeys 4 / config 3 / captcha 3 / stars 2
```

### ② `.well-known` 按 Accept 头分裂（`TestClient` 实跑，隔离环境）

| 路径 | `Accept: */*` | `Accept: application/json` |
|---|---|---|
| `/.well-known/oauth-protected-resource` | `200 text/html`（index.html） | `404 application/json` `{"error":{"code":"NOT_FOUND","message":"Entry not found: .well-known/oauth-prote...` |
| `/.well-known/oauth-authorization-server` | `200 text/html` | `404` 同上 |
| `/.well-known/jwks.json` | `200 text/html` | `404` 同上 |
| `/api/v1/definitely-not-a-route` | `404 application/json` `{"detail":"Not found"}` | 同左 |

机制确认：`main.py` 的 `serve_spa_catchall`（注册在全部 router 之后）判 `path.startswith("api/")` 或 `"health"` 才 404，否则 `_prefers_json(accept)` 为真时转 `resolve_entry_raw(request, path)`，把 `.well-known/...` 当 slug 查 → 404 "Entry not found"。**两种响应都是错的，但现象不同。**

### ③ `pv_` 全权实证：**管理员用自己的 `pv_` Key 能删用户**（本轮重新复现，完全成立）

隔离环境实跑序列与结果：

```
register admin1 -> 201
(DB 直改 is_admin=1) -> promoted
login -> 200
POST /api/v1/apikeys -> 201, key=pv_FeWBOllX3k1JIwI2WH9saBGW9_IdRoDd
GET  /api/v1/admin/stats  (Bearer pv_...) -> 200
GET  /api/v1/admin/users  (Bearer pv_...) -> 200
DELETE /api/v1/admin/users/{victim} (Bearer pv_...) -> 204
victim 仍存在？ count=0   ← 用户被实际删除
```

即：为"脚本调 API"设计的 Key 等价于管理员账号密码，可执行**不可逆**操作。这是 D5 必须裁决的问题。

### ④ 其它已核实事实（代码直读 / grep 实测）

| 事实 | 证据 |
|---|---|
| `scope` 概念不存在 | `grep -c scope backend/peekview/auth.py backend/peekview/api/_shared.py` → **0 / 0** |
| OAuth 概念三处 src 零命中 | `grep -rni oauth backend/peekview frontend-v3/src packages/mcp-server/src` → **0** |
| MCP 无 stdio 传输 | `StdioServerTransport` 在 `mcp-server/src` **零命中**；4 处 `stdio` 全部是 `cli/service.ts` 的 `spawn(..., {stdio:'inherit'})` 子进程参数，与 MCP 传输无关。传输只有 `StreamableHTTPServerTransport`（`server.ts:198`） |
| MCP 认证只查前缀 | `server.ts:104` `if (!authHeader.startsWith('pv_'))` → 401 `'Only PeekView API Key (pv_ prefix) is supported'`；从不验证该凭证是否"签发给 MCP" |
| MCP token 原样转发 | `client.ts:39` `'Authorization': \`Bearer ${userToken}\`` + `X-PeekView-Source: mcp`（单一转发点） |
| JWT 载荷 | `auth.py:110-114` 只有 `sub`/`exp`/`iat`，**无 aud/iss/typ/scope**；`decode_access_token` 只 `jwt.decode(token, key, algorithms=['HS256'])` |
| cookie 分支无类型判别 | `auth.py:158-161` 任意 cookie token 都送 HS256 验证（`_looks_like_jwt` 只判 3 段——但 cookie 分支根本不过 `_looks_like_jwt`） |
| `pv_` 验证后直接返回 User | `auth.py:181-189` → `service.verify_api_key(key_value)` 返回 `(user, _api_key_obj)`，`user` 直接 return |
| `ApiKey` 无 scope 字段 | `models.py` `class ApiKey`：`user_id`/`name`/`key_prefix`/`key_hash`/`expires_at`/`last_used_at`/`created_at`/`updated_at` —— **无 scope、无用途、无 audience** |
| `User` 权限字段 | `UserBase` 含 `is_admin`、`is_active`；`get_current_user` 检查 `user.is_active` |
| 全局 master key | `_shared.py:90-118` `_is_global_api_key_auth`，裸 `Authorization` / `X-API-Key`，无用户绑定，只授全局读 |
| L4 现状 | `entry_service.py:89-104` `can_read_entry(entry, user_id, is_admin, is_team_member, is_team_owner)`：`if entry.is_public or is_admin: return True`；`user_id is None → False`；否则 `owner_id == user_id or is_team_member or is_team_owner` |
| 前端 11 条路由 | `/` `/explore` `/publish` `/settings` `/settings/apikeys`(redirect) `/stars` `/teams` `/users/:username` `/admin` `/:slug` `/:slug/f` `/:pathMatch(.*)*` —— **无 `/login`**；`/admin` 缺 component → `NotFoundView` |
| Settings 四 tab | `validTabs = ['profile','security','apikeys','user-manager']` —— **无"已授权应用"** |
| `FRONTEND_ROUTES` | `frozenset({"", "explore", "settings/apikeys", "login"})` —— `/login` 在列但前端无该路由 |
| `token_expire_days` | `config.py:285`（默认 7 天）；`allow_anonymous_create` 默认 `True`（`config.py:293`） |
| secret key | `auth.py:26-28` `JWT_ALGORITHM="HS256"`，`SECRET_KEY_FILE = ~/.peekview/.secret_key`，会话 JWT 与第三方共用同一密钥 |
| 加密依赖 | `python-jose[cryptography]>=3.3.0`（venv 实为 jose 3.5.0），**无 authlib**（P0 已在 venv 实测 `ModuleNotFoundError`） |

### ⑤ 主 Agent 对 P0-brief 的独立判断

- P0 的 3.3「修正二」成立且重要：`require_auth` 端点（`/auth/me`、`/apikeys`）无效凭证确实返 401；**只有允许匿名访问的端点**才不可区分。C8 必须按这个口径写。
- P0 的 A1–A13 与上述逐条一致，**未发现漂移**。但 A1–A13 是否全部涵盖了你复核时发现的问题，需你判断——brief 3.8 明确要求 S0 独立复核并"排除运行时动态加载可能"。

## 未验证断言（主 Agent 派发时未验证的推断，**你必须自己核实或标注**）

1. **`is_active` 链路完整**：P0 称「用户被 disable 后 JWT 与 `pv_` 均在下次请求即 401（`apikey_service.py:198` 检查 `user.is_active`），登录也拒绝」——主 Agent 只读代码见到 `verify_api_key` 有 `User.is_active` 检查、`get_current_user` JWT 分支有 `user.is_active` 检查，但**未实跑** disable → 401 的完整时序。C12 若据此写 BDD，须自己实测确认。
2. **API Key 撤销后的生效延迟**（P0 的 U8）：P0 自己说未取得数据。主 Agent 同样**未测**。不要凭推测写数值。
3. **登录/登出/改密对已签发 JWT 的影响**（P0 的 U11）：**未实测**。
4. **authlib 的 AS 集成层覆盖率**：P0 8.1.1 称「AS 侧只有 flask_oauth2/django_oauth2，无 starlette/fastapi」，来自 P0 解包实测。主 Agent **未独立复核**该 wheel 内容。这是 S1/D8 的输入，P1 只需把它当"待 S1 确认的前提"引用，不要当已定事实写进 BDD 判据。
5. **现有 E2E 基建能否支撑 S5 验收**（P0 的 U6）：TPV0097/TPV0098 未完成。P1 若声明 E2E 类 BDD，须说明降级路径。
6. **`make test-quick` 的实际基线通过数**：`project.md` 写 ~1068 passed，但这可能已漂移（TPV0104 记录后端 1205 passed）。主 Agent **本轮未跑全量**。你若要引用基线数值，请自己跑或标注"待 P5 实测"。
</objective_info>
