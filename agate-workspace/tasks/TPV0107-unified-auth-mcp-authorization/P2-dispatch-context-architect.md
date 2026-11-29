---
phase: P2
generated_by: 主 Agent
task_id: TPV0107
role: architect
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令，不是参考信息。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

产出 `P2-design.md`：把 P1 的 **45 条 BDD** 转化为可实现的技术方案。本阶段的核心工作不是"写一份设计文档"，而是**裁决 P1 的 Q1–Q16 这 16 个架构决策**，并把每个决策落成可执行的设计 + 可验证的落点。

**这是本任务最关键的一步**：P1 只定义了"要回答什么"，答案全在 P2。Q1–Q16 里任何一项空转，S2–S5 都会失去方向。

### 已定决策（用户裁定，**不得推翻**，也不得"顺手更完善"）

| 决策 | 内容 | 可判定含义 |
|---|---|---|
| **D1** | AS **逻辑独立、部署内置** | ① 代码边界独立：AS 是独立模块（service + router），**不在 `auth.py` 内**——判据是 AS 相关代码不与 `get_current_user`/JWT 会话逻辑混在同一文件 ② **不新增进程/端口/容器**：仍由现有 `create_app()` 装配、现有 uvicorn 承载，部署单元数量不变 ③ 状态设计上可分离：AS 表不通过外键**强耦合**到"只能同库" |
| **D4** | Grant 保留**最小 Scope**，只做**粗粒度**（如读写）；**粒度须先由「58 API × 6 MCP 工具 × 实际风险」对照表推出**，不预设细粒度；API Key 保留兼容、**不强制** Key Scope、**不要求**改造成 Grant | P1 §5 已备齐原料（58 API 分布 + MCP 6 工具映射），你的工作是**从表推出**类别数，不得凭空定 `docs:read`/`docs:write` |
| **8.3** | 三类权限**交集非并集**：`allow = UserPerm(L3) AND CredentialOrGrantLimit(L2) AND ResourcePolicy(L4)` | **I1** Scope 不能提权（Grant 有 write 但 User 无权写 → 拒）· **I2** 缺省拒绝（无 scope ≠ 无限 scope）· **I3** L4 不被 L2 短路 |

**变更门槛（用户原话）**：「如果代码审计发现存在足以推翻这些选择的实际技术约束，应提供具体证据、影响和替代方案，再提出变更，而不是自行扩大建设范围。」→ 若你真发现推翻依据，按 P0 §8.5 写「证据 + 影响 + 替代方案」三件套并**报告主 Agent**，不得自行扩边。

### 必须裁决的 16 个问题（P1 §7，逐条给答案）

| # | 问题 | 关联 |
|---|---|---|
| Q1 | 四类凭证如何**无歧义**区分？判别失败如何不降级？ | D2、BDD-10、P1 §4.2 的 6 个判别点 |
| Q2 | 无状态 Token 如何做到**可验证即时撤销**？是否必须引入有状态校验？多实例如何传播？ | D3、BDD-20/21/22 |
| Q3 | `EntryShare` 复用泛化成 Grant，还是另建 Grant 体系？双语义漂移如何避免？ | §4.6、BDD-5 |
| Q4 | `pv_` 全权语义：保留现状 + 记风险，还是提供**可选**限权能力？（D4 已收窄：不得全面改造） | D5、BDD-12 |
| Q5 | MCP 四类部署场景各自认证方式？是否需要 stdio？ | D6、BDD-33/37 |
| Q6 | 下游凭证：token exchange？按场景分凭证？MCP 作为独立 RS 后再取下游凭证？ | D7、BDD-34 |
| Q7 | 组件选型：Python 侧与 Node 侧各选什么？**须计入框架适配工作量** | D8、C7 |
| Q8 | CSRF 与授权确认流程如何保护？（现状零机制） | C25、BDD-45 |
| Q9 | Token 生命周期：有效期、是否 refresh、轮换策略（**必须成对裁决**，旧方案在此自相矛盾过） | D9 |
| Q10 | 管理员配置边界：哪些实例级、哪些用户级？关闭 OAuth 的实例如何表现？ | D10、BDD-24 |
| Q11 | 迁移与兼容：现有 `pv_` 用户如何不受影响？旧 Token？回滚路径？ | D11、BDD-38 |
| Q12 | 四层关系各在哪一层代码验证？Python/Node 两端如何不漂移？ | D12、BDD-3/33 |
| Q13 | **Scope 粒度**：以 58 API 为基准还是 6 MCP 工具为基准？同质风险组如何划分？ | D4、BDD-29 |
| Q14 | `EntryShare` 在 I1–I3 中的位置：是否需 scope？若不需要，I2「缺省拒绝」如何与其**既有放行行为**共存？ | §4.6、BDD-5/31 |
| Q15 | `allow_local` 旁路（未认证即可删任意 entry）如何处理？ | §1.2 表四、BDD-2 |
| Q16 | **admin 在 I1–I3 中的位置**：是"绕过 L4 的旁路"还是"合取式中一个可满足的因子"？ | §8.3 I3、BDD-32 |

**Q14 / Q16 是两个已知的语义冲突点，必须给出明确裁决**，不能写"待后续确定"：
- Q14：`EntryShare` 是**无 scope 但能读私有资源**的既有路径，当前行为 = **放行**。若判它属 Grant 类，I2「缺省拒绝」与它直接冲突（按 I2 今天就该被拒，但现状 200）。只能在「补 scope 语义 / 给 I2 豁免并写明理由 / 判它不属 Grant 类」三者中选一并说明。
- Q16：现实现 `can_read_entry` 首行 `if entry.is_public or is_admin: return True`（`entry_service.py:97`）——**admin 直接短路 L4**，而 I3 要求"L4 不被 L2 短路"。这两个约束不兼容，必须显式定义 admin 的位置。

**Q15 的边界（主 Agent 已裁决，按此执行）**：`allow_local` 旁路**不纳入本任务范围**。理由：改变的是既有 local 模式部署语义，属产品/兼容判断；用户 §10 明确「不允许为追求架构完整性无限扩大任务」。但你的设计**必须**：① 在影响面梳理里登记它（作为"已知不改"项 + 理由）② 确保 S2 的 L4 统一化**覆盖 `delete_entry` 这条路径**（届时旁路会被自然收敛，但**不承诺**本次修掉旁路本身）③ 在 P2 里写明这个边界，避免 P4 implementer 顺手改。

### 硬性规格（gate 会机械校验，缺一即 exit 1）

1. **frontmatter 四字段**（写入 `---` 块，不写正文）：
   ```yaml
   candidate_count: N        # int ≥2（本任务非 trivial，必须 ≥2）
   packages: [peekview, mcp_server, frontend-v3, docs]   # 与 P1 一致
   domains: [backend, frontend, mcp, security]           # 与 P1 一致
   ui_affected: true
   ```
2. **候选方案 ≥2 + 权衡 + 选择理由**：gate 检查正文含「权衡」或「选择理由」关键词。本任务**必须真的给 2 个实质不同的候选**（如 AS 实现路线：复用 authlib rfc6749 核心 + 自写 Starlette 适配层 / 另一条独立路线），不要写"真方案 + 明显更差的陪衬"。降级压力下的稻草人方案没有价值。
3. **`## UI 设计` 节**（`ui_affected: true` 必含）：须含**渲染形态声明**（与 P1 frontmatter 的 `ui_render_shape: layout` 一致，gate 做规范化值比对）、维度选择（P1 声明的是 `布局结构`/`交互行为`/`视觉呈现`）、以及按形态适配的 checklist（布局型必含 布局/交互/视觉 三类）。规格见 `{agate_root}/assets/execution-roles/architect.md`「UI 设计节」。
4. **`gate_commands`**（正文，用 `agate-md-field-set-gate-commands.py` 写入，别手写）：
   - 必须引用 **Makefile target**（项目 `project.md` 明确「gate_commands 必须引用 Makefile target，不手写裸命令」）
   - `ui_affected: true` → **`P5_e2e` 必填**
   - 本任务涉及 4 个域，建议按独立 key 分别声明（`P5` / `P5_frontend` / `P5_mcp` / `P5_e2e`），**不要用 `&&` 拼成一条**（短路会掩盖后半段）
   - 每 key 声明 `{key}_timeout_seconds`（单测 120s / E2E 300-900s / 构建 600s）
   - 项目既有 target：`make test-quick`（后端 pytest，实测 **1223 passed / 3 skipped**）、`make test-frontend`（vitest）、`make test-mcp-unit`、`make lint`、`make typecheck`、`E2E_SPEC=... make debug-test`
   - **禁止声明 `P3_xxx`**（只允许裸 `P3`）
5. **`files_to_read`**：P4 implementer 的上下文地图（文件路径 + 为什么读），控制其上下文。本任务面很宽，这一栏质量直接决定 P4 效率。
6. **`env_constraints`**：确认/细化 P0 的 debug 环境约束。
7. **`minimal_validation`**：**本任务必须做**（方案依赖外部系统行为/安全模型——OAuth 流程、`.well-known` 路由顺序、CSRF 都要真验证）。写清你跑了什么、看到什么。纯推演不算。
8. **`dispatch_plan`**（可选但本任务强烈建议）：4 个域、面很宽，应声明批切分。格式见 P2 卡片「dispatch_plan 机器字段」。注意 `mode`/`batches[].complexity` 的枚举值必须合法，`batches` 数量 ≤ `parallel_limit`。

### 影响面梳理（强制三节，不得省）

1. **改什么（Modify）**：逐文件/逐模块列改动点 + **关联 BDD 编号**。落点必须细到"哪个文件的哪个函数/小节"，不写"相关代码"。P1 §4 已给出同类扫描清单（`can_read_entry` 仅 1 消费点 + L4 另有 8 处散写、`require_admin` 9 端点、6 个凭证判别点、`get_current_user` 16 消费点、`is_admin` 103 行），你要在其上做**候选方案级**细化。
2. **不改什么（Not Modify）**：显式列出"看起来该改但决定不改"的文件/范围 + 理由。**必须包含 `allow_local` 旁路**（见上 Q15 边界）。这一栏比"改什么"更容易漏，是 P4 判边界的依据。
3. **风险在哪（Risk）**：每条风险配一条缓解措施。高频项：跨模块引用、双源同步、schema 变更、并发/资源竞争、**Python/Node 两端权限逻辑漂移**（P0 R5）。

梳理须有客观证据（grep 命中清单 / 读过的消费方代码 / 既有 gate 口径），不是凭印象。

### UI 设计要点（本任务前端新增两块）

- 「已授权应用」管理视图（在 `SettingsView.vue` 新增 tab——现有 `validTabs = ['profile','security','apikeys','user-manager']`）
- OAuth 授权确认页（新路由；注意 A9：`/login` 在 `FRONTEND_ROUTES` 但**前端无该路由**，登录实为 `LoginDialog.vue` 弹窗）
- **关键陷阱（BDD-43）**：`FRONTEND_ROUTES` 是硬编码白名单 `frozenset({"", "explore", "settings/apikeys", "login"})`，新路由不登记就会被 SPA catch-all 当 entry slug 查（返 "Entry not found"）。设计里必须写明登记动作与验证方式。
- 遵循 `{project_root}/DESIGN.md`（前端设计系统）。P1 已声明 `ui_render_shape: layout` 与三维度。

### 约束

- **不实现代码**：P2 只产出设计与导航，不写实现（P4 才实现）。可以做 minimal_validation 的小验证脚本（放 `.agate-tmp/`，不要入库）。
- **不新增 BDD、不改 P1**：若发现 P1 有缺口，写 `[SCOPE+]` 报告主 Agent，不要自行改基线。
- **不选具体库之前先看事实**：P0 §8.1.1 已核实 authlib 1.9.10 的 AS 侧 integrations **只有 flask_oauth2 / django_oauth2，无 starlette/fastapi**；但 `rfc6749/authorization_server.py` 中 `flask`/`django`/`request.args`/`request.form` 各 **0** 次命中、`flask_oauth2/authorization_server.py` 仅 **165 行** ⇒ 协议逻辑可复用、框架适配须自写。**这条来自 P0 解包实测，主 Agent 未独立复核**——你若把它作为选型依据，请自己核实（`pip download authlib==<版本> --no-deps -d .agate-tmp/`）。
- 产出末尾跑 `check-frontmatter.py` + 预跑 `check-gate.py P2`（会因 `P2-review.md` 不存在而 exit 1，属预期）。

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（**主输入**，1011 行，45 条 BDD + §4 同类扫描 + §5 D4 原料 + §7 的 Q1–Q16）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P0-brief.md`（641 行，含 A1–A13 / C1–C32 / R1–R8 / §8.1.1 authlib 事实）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-review.md`（复审报告，含 10 条 WARNING，尤其「新1~新6」）
- `{project_root}/AGENTS.md`（项目铁律、测试命令、环境隔离）
- `{project_root}/DESIGN.md`（前端设计系统）
- `{AGATE_WORKSPACE}/agents/project.md`（gate 命令、测试基线、发布约定）
- `{AGATE_WORKSPACE}/tasks/TPV0105-mcp-oauth-remote/P0-brief.md`（**已作废**旧方案，1290 行，含 D1–D11、33+ 验收场景、17 条未验证断言、两轮独立审查记录）—— **只读参考，复制其结论前必须重新验证**，其架构假设已被用户作废，不得直接继承

源码（按需读）：
- `backend/peekview/auth.py`（JWT / `get_current_user` / `require_auth` / `require_admin` / secret key）
- `backend/peekview/api/_shared.py`（`_looks_like_jwt` / `_is_global_api_key_auth`）
- `backend/peekview/models.py`（`User` / `ApiKey` / `Entry` / `Team` / `EntryShare`）
- `backend/peekview/main.py`（`FRONTEND_ROUTES` / `_prefers_json` / SPA catch-all / 全局 API key 中间件）
- `backend/peekview/services/entry_service.py`（`can_read_entry` / `delete_entry` 的 `allow_local`）
- `backend/peekview/services/apikey_service.py` / `share_service.py`
- `backend/peekview/config.py`（`server.api_key` / `auth.*` / `token_expire_days`）
- `frontend-v3/src/router.ts` / `views/SettingsView.vue` / `components/LoginDialog.vue`
- `packages/mcp-server/src/server.ts` / `client.ts` / `tools/index.ts`
- `scripts/probe-runtime-baseline.py`（**P1 新入库的基线探针**，48 格矩阵 + A1–A13 断言；跑它可复现现状）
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
## 环境状态（主 Agent 本轮实测）

- 项目版本 `peekview=0.28.0` / `mcp_server=0.12.0`；工作树干净；HEAD 含 P1 提交 `f7204b18`
- 后端 pytest 9.1.1 / ruff 0.15.18 / 前端 vue-tsc 5.9.3 / vitest 1.6.1 / MCP node_modules 就绪
- 测试基线（**主 Agent 亲跑**）：`make test-quick` = **1223 passed, 3 skipped, 0 failed**（exit 0，33s）；`pytest --collect-only` = **1226** collected
- 生产 `:8080` / `~/.peekview/` / pipx **全程不得触碰**；调试用 `make debug`（`:8888` + `/tmp/peekview-debug/`）

## 关键查证结果（可复核）

### 凭证判别点（P1 §4.2 已做实，主 Agent 抽查一致）

| 点 | 位置 |
|---|---|
| `_looks_like_jwt`（只判 3 段） | `api/_shared.py:85-87` |
| `pv_` 前缀判定 | `auth.py:182` |
| cookie 分支（**无类型判别**，不过 `_looks_like_jwt`） | `auth.py:158-161` |
| `_is_global_api_key_auth` | `api/_shared.py:90-118` |
| 全局 API key 中间件放行面（**不含 `.well-known`**） | `main.py` 中间件段 |

### 已实测的关键行为（可直接引用，但建议自己复跑）

| 事实 | 证据 |
|---|---|
| `.well-known` 双 Accept 不同 | 未设 master key：`*/*` → `200 text/html`；`application/json` → `404 {"error":{"code":"NOT_FOUND","message":"Entry not found: .well-known/..."}}` |
| 设 `PEEKVIEW_SERVER__API_KEY` 后 | `.well-known/*` 在中间件层即 **401**，两种 Accept 都到不了端点（`reachable_at_all=False`） |
| admin 用自己 `pv_` | `GET /admin/stats` 200、`GET /admin/users` 200、`DELETE /admin/users/{id}` **204 且用户真被删** |
| **无凭证可删任意 entry** | `server.api_key` 为空时，`DELETE /api/v1/entries/{slug}` 对**公开与私有 entry 均返 200 且真删除**；同环境匿名 `PATCH` 正确返 404。根因 `api/entries.py:477` `allow_local = no_server_auth and current_user is None` → `entry_service.py:993` 跳过全部 owner 检查 |
| 登出后旧 JWT | 仍 **200**（改密后亦然）。现有系统唯一能使已签发凭证失效的路径是 **disable 用户** |
| 三类撤销参照 | disable → JWT/`pv_`/重登全 401（立即）；撤销 API Key → 立即 401（往返 2.4ms，单实例）；撤销 share → 立即 404。**三者都是"查库"模型** |
| `EntryShare` 结构 | `models.py:370-404`：`entry_id`/`token_hash`(SHA256,unique)/`token_prefix`/`expires_at`/`max_views`/`view_count`/`created_by`/`revoked_at` —— 已是 Grant 形态（资源范围 + 有效期 + 用量上限 + 授予者 + 可撤销 + 有状态校验） |
| `FRONTEND_ROUTES` | `frozenset({"", "explore", "settings/apikeys", "login"})` —— 硬编码白名单 |
| 前端 11 条路由 | 无 `/login`；`/admin` 缺 component → `NotFoundView` |
| MCP 转发点 | **2 处**：`client.ts:39`（业务请求）+ `client.ts:136`（`validateToken` 反查 `/auth/me`）；另有 `client.ts:222` 无凭证公网抓取（不发 token） |
| MCP 传输 | 只有 `StreamableHTTPServerTransport`（`server.ts:198`），`StdioServerTransport` **零命中** |
| MCP 认证 | `server.ts:104` 只查 `pv_` 前缀，从不验证凭证是否"签发给 MCP" |

### P1 已完成的两处修正（不要沿用旧口径）

- `require_admin` 生产消费点 = **9 个端点**（全在 `api/admin.py`），非 P0 说的 10
- `is_admin` = **103 行**（行数口径）；词频口径为 141；`require_admin` 的 9 是**端点口径**。三者不可互相换算

## 未验证断言（主 Agent 派发时未验证，你若据此选型须自行核实）

1. **authlib 1.9.10 的 AS 集成层覆盖范围**（只有 flask/django、无 starlette/fastapi；`rfc6749` 核心与框架无关；Flask 集成层 165 行）——来自 P0 解包实测，**主 Agent 未独立复核**。这是 Q7 选型的核心依据，**必须自己验证**。
2. **`allow_local` 旁路在生产是否生效**：主 Agent 核实了 `~/.peekview/config.yaml` 的 `server` 块只有 `base_url`/`port`（未设 `api_key`），据此推断旁路生效；但**未验证**生产是否通过环境变量或 systemd 注入该值（`systemctl cat peekview` 无输出，可能权限不可见）。你的设计只需登记该边界，不需解决它。
3. **MCP SDK 版本与 `server/auth/` 能力**：P1 提到「MCP SDK 1.29.0 含 `server/auth/` 但 `MCP SDK ≠ 完整 AS`」——主 Agent **未复核**该版本与能力面。Q7/Q8 若涉及 Node 侧选型须自己查 `packages/mcp-server/package.json` 的实际版本。
4. **`scripts/probe-runtime-baseline.py` 的 ruff 合规性**：复审实测 `cd backend && ruff check ../scripts/...` → **4 处 SIM115**（`open()` 未用 context manager）。当前 `scripts/` 不在 `make lint` 门禁面（`Makefile:193` 只扫 `peekview/` `tests/`），故不阻断；但你若在 gate_commands 里新增扫 `scripts/` 的 lint 命令，这 4 处会变红。
5. **多实例撤销传播**：P1 的撤销延迟数据（Key 撤销 2.4ms）是**单实例**测量，未测多实例/缓存场景。Q2 若涉及多实例传播，不要引用该数值作为多实例证据。
</objective_info>
