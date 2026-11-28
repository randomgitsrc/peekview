---
phase: P1
generated_by: 主 Agent
task_id: TPV0107
role: analyst
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

**增量修订** `P1-requirements.md`，修掉 `P1-review.md` 的 **7 条 BLOCKER** + 主 Agent 指定的 **6 条 WARNING**。产出仍是原路径的 `P1-requirements.md`。

**这是修复轮，不是重写**。评审明确结论：「基线主体坚实……7 条均有可执行修法，不需要重做基线」。请保留评审确认通过的部分（见下方「不得推翻」清单），只做定点修改。

### 必读的上轮产出

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-review.md` —— **你的修复清单源头**，读全文（尤其「BLOCKER 汇总」「WARNING 汇总」「BLOCKER-5 详细」「BLOCKER-6 详细」「BLOCKER-7」各节）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md` —— 你上轮的产出，本次修订对象
- 上轮 dispatch-context `P1-dispatch-context-analyst.md` 的约束仍然有效，本次不重复

### BLOCKER 修复清单（7 条，全部必须修）

**BLOCKER-7（最高优先级，纯机械，先修这条）**
`P1-requirements.md` 第 677 行与第 862 行的**散文正文**里包含完整的 `[NEED_CONFIRM]` 标记串（分别是「**无任何未决 `[NEED_CONFIRM]`**」与「不标 `[NEED_CONFIRM]`」）。`check-gate.py` 用全文子串匹配，命中即判「格式不合规」并 exit 1。
主 Agent 已独立实测确认：把 `P1-review.md` 的 status 改成 `approved` + agent 正确后，gate 仍 **exit 1**，唯一原因就是这两处；仅把这两处替换掉，gate 即 **exit 2**。
→ **修法**：把这两处的字面标记改写成不含 `[NEED_CONFIRM]` 完整串的表达（例如 `[NEED_CONFIRM-PROSE]`，或改写为「待人工确认标记」中文表述）。**注意**：`## 6. 待确认清单` 那一节的 `[NO_NEED_CONFIRM]` 行**必须保留**（那是合法声明，gate 靠它判无待确认项）。

**BLOCKER-1（BDD-1）**
- Given 声称「仓库内存在本次 S0 建立的可复跑探测脚本」，实际脚本在 `.agate-tmp/p1-s0/probe.py`，而 `.agate-tmp/` 被 `.gitignore:105` 忽略 → 「仓库内存在」不成立。
- Then 要求运行时探针产出「A1–A13 每条的判定」，但 A1–A13 是**静态代码直读结论**（如「`decode_access_token` 只验签名与 exp」），运行时探针原理上产不出。
→ **修法**（两条都要）：① 把探测脚本落到**受 git 跟踪的路径**（建议 `backend/tests/tools/` 或 `scripts/` 下，命名避开测试收集模式以避免抬高基线；若放 `backend/tests/` 下须确保文件名不匹配 `test_*.py`）；Given 改为该受跟踪路径。② 把 Then 拆成两类可判定产物：**运行时可观测项**（58 个 API 操作数、`.well-known` 双 Accept 响应、三类撤销时序）与**静态事实项**（A1–A13 由脚本以「grep/AST 断言 + 期望值」形式核验，而非"运行探针生成结论"）。若某项确实只能人工直读，就把它从 BDD-1 移出、写进「静态事实核对表」并说明其核验方式。

**BLOCKER-2（BDD-2）**
Then 的比对基准是「48 格状态码矩阵」，但 P1 正文 §1.2 的表只有 18 格且不含写/删路径 → 无判定基准。
→ **修法**（二选一，选了要说理由）：① 在正文补齐完整的 4 凭证态 × 3 资源 × 4 路径 = 48 格矩阵；② 把 BDD-2 收窄为「与已列明的 N 格逐格一致」，并在正文给出 N、格点清单（凭证态 × 资源 × 路径 的具体组合）。两种都要保证 Then 里出现的每个数字都能在正文找到对应物。

**BLOCKER-3（BDD-28）**
「不存在只有同库才能成立的强耦合语义」是**无探测范围的全称否定断言**（违反「先证后说」的否定性声称要求），且 Then 是设计文档结论而非可观测行为。
→ **修法**：改为可测断言，例如「`PRAGMA foreign_key_list(<AS 表>)` 的结果中不存在 `on_delete=CASCADE` 指向 `users` 的外键」或「删除 `users` 表中某用户行后，AS 的 client/grant/token 表对应行仍存在（不被级联删除）」。阈值/命令/期望结果都要写死到可执行程度。

**BLOCKER-4（C25 / CSRF 无 BDD）**
§10 宣称「C1–C32 全部有对应 BDD……无遗漏」，但 C25 只落到 §7 Q8 与「P6 逐条验收」，**BDD-42 只断言"拒绝→无 Grant / 同意→有 Grant"，不含任何 CSRF 判据** → 声明与实际不符。
→ **修法**：**新增一条 BDD-45**（追加到编号末尾，不要重排现有 1–44，避免大范围改号风险），内容为跨站请求保护：Given 攻击者构造跨站表单/链接请求授权确认端点并携带受害者会话 Cookie，When 以受害者浏览器发起，Then 请求被拒（403 或要求一次性 token 校验），且**不产生任何 Grant**。判据须明确**不得仅以 `SameSite=Lax` 算通过**（现状实测 `grep -rniE "csrf|xsrf"` 三处 src = 0 命中，`samesite="lax"` 4 处，即当前零 CSRF 机制）。同时更新 §10 的 C25 行指向 BDD-45，并复核「无遗漏」这句话是否还有其他同类缺口（C7/C31 也属于"落 P2/P8"的，说明要写清它们的验收落点形态，不要与"有 BDD"混为一谈）。

**BLOCKER-5（`change_type: refactor` 错误声明）**
本任务新增大量当前不存在的外部行为（`.well-known` 端点、AS 模块、两个新页面、MCP OAuth 链路），不属"仅改内部实现、不改外部行为"的重构。该声明与 §8.2「P3 保留理由：risk=high 必须走 TDD 红灯」**自相矛盾**。
→ **修法**：**删除 frontmatter 的 `change_type: refactor` 行**（`refactor` 是当前唯一受支持的枚举值，不能改成别的值；缺省 = 功能任务），并同步删除或改写 §8.1 表格里 `change_type` 那一行（§8.1 是正文复述，不要留一个与 frontmatter 不一致的残留）。
用 `agate-md-field-set` 无法"删除"字段时，按脚本提示处理；若确实只能手工删除该行，那是唯一允许手工编辑 frontmatter 的例外，删完必须重跑 `check-frontmatter.py` 验证。

**BLOCKER-6（`packages` 名与实际发版单元不对齐）**
`peekview-backend` / `mcp-server` 与项目真实发版单元名不符（`VERSIONS.json` 的键是 `peekview` 与 `mcp_server`）。
→ **修法（主 Agent 裁定，按此执行）**：改为
```yaml
packages:
- peekview
- mcp_server
- frontend-v3
- docs
```
理由说明：`peekview` 与 `mcp_server` 是**唯一两个独立版本槽**（`VERSIONS.json`）；`frontend-v3` 版本号由 `scripts/sync_versions.py` 联动到 `peekview` 键（非独立槽），`docs` 无版本槽——这两个保留是为了保住 P7 一致性检查的跨文件核对面（项目先例 TPV0104 即用 `[peekview, frontend-v3, docs]` 并通过 P8）。**必须在 §8.1 明确写一句**：「独立发版单元 = `peekview`、`mcp_server` 两个；`frontend-v3`/`docs` 为受影响模块，无独立版本槽，其 `bump_type` 随主包」，以免 P8 releaser 误以为要跑 4 个独立发版。

### 主 Agent 指定的 WARNING 修复（6 条，也要修）

- **W-2**：§4.2 写 `main.py:343` 硬编码 `pv_`，实为 `main.py:345` + `main.py:351` **两处**（`:343` 是注释）。请自己复核后改正，并在同类扫描里体现"两处都须改"的漏改风险。
- **W-3**：§4.1 写 `require_admin` 测试数 8，实测 13。改正（或标注口径）。
- **W-4（实质问题，非纯精度）**：BDD-22 Then 首句允许"其他凭证"成功、末句判据要求不得成功，**双出口不自洽**；且「Grant 专属操作」未定义。请拆成 BDD-22a（撤销该凭证本身 → 后续使用被拒）与 BDD-22b（撤销后改用其他凭证的结果与原 Grant 无关，用"移除前后差分"断言），或等价地改写为单出口可判定形式。
- **W-5**：BDD-44 偏离强制句式「Given seed 数据 → 页面有内容」——其 Given 额外要求"完成一次完整 OAuth 授权"，而实测 `scripts/seed-debug.py` 不产生 grant（`grep -E "oauth|grant|授权"` 零命中），单跑 seed 得空态。请按两种方式之一处理：① 扩充 seed 数据/文档步骤，使"按文档 seed"即包含授权动作；② 把 BDD-44 的 Given 明确写成「按项目文档执行 seed **并完成文档记载的授权步骤**」，同时在需求里登记该文档步骤为交付物（P8 文档清单已含 C31，可挂靠）。
- **W-7**：BDD-32（I3：L4 不被 L2 短路）与现状冲突——现实现 `can_read_entry` 首行 `if entry.is_public or is_admin: return True`（admin 直接短路 L4）。这是**正确的新增要求**，但须在需求里显式预告：P2 必须定义 admin 在合取模型中的位置，否则 I3 与现有 admin 语义冲突。加一句到 §3.8 或 §7。
- **W-8（机械）**：frontmatter 缺 `suggest_resolved:`，导致 gate 对 2 条 SUGGEST 各报一条 WARNING。请用 `agate-md-field-set` 把这两条 SUGGEST 的描述写进 `suggest_resolved`（描述须与正文 `[SUGGEST: ...]` 行逐条匹配）。
- **W-10（实质问题，影响 PASS/FAIL 判定）**：主 Agent 与评审都在实测中发现——当设置了 `PEEKVIEW_SERVER__API_KEY` 时，`.well-known/*` 会在全局 API key 中间件层直接返 **401**（放行面不含 `.well-known`），两种 Accept 都观测不到 §1.2 记录的 200-HTML / 404-EntryNotFound。BDD-16/17/18 **未声明验收用哪种配置** → 环境选择决定 PASS/FAIL。请给这三条各加明确的配置前提（"在未设 `PEEKVIEW_SERVER__API_KEY` 的默认配置下"与"在已设该变量的配置下"分别验证，或声明验收配置 + 理由），并同步更新 §12 的 U9。

### 不得推翻的部分（评审已独立验证通过，改坏了等于退步）

1. **BDD-7 / BDD-8** —— 本次质量最高的一对，精准避开 P0 §3.3 两个陷阱。**一个字都不要动**。
2. **BDD-16 / BDD-17 分列**（可加配置前提，但不得合并成一条）。
3. **BDD-20 / BDD-21 的形态** —— 不写凭空毫秒阈值、改为「测量方法 + 实测值 + 环境」，形态正确，保留。
4. **BDD-30 / BDD-31 / BDD-32 的反例对照** —— 保留（BDD-32 只加"P2 须定义 admin 位置"的预告，不改判据）。
5. **BDD-5 对 `EntryShare` 的覆盖与处理方式** —— 保留（登记为隐含需求 + S1 必答问题 + BDD 覆盖判据）。
6. **D1 / D4 / 8.3 未被推翻**，不得借修 BLOCKER 之机改动这三项。
7. **`[NO_NEED_CONFIRM]` 判定**（本次只是修掉散文里的标记串，不是改成有待确认项）。
8. `ui_render_shape: layout` + 三维度、`ceremony: full`、`phases` 全量 P1–P8 —— 全部保留。

### 另需补一处（评审 D-c 的下游传导缺口）

§7 Q3 只问「`EntryShare` 复用还是新建」，**没问「若复用，它是否受 8.3 的 I2『缺省拒绝』约束」**。而 share token 正是一条**无 scope 但能读私有资源**的既有路径（现有行为 = 放行）。若 S1 判其属 Grant 类，I2 与既有行为直接冲突。这正是 P0 U14「S0 须确认现有路径是否隐含『无 scope = 无限 scope』默认值」的未闭合处。
→ 请新增 **Q14**：「`EntryShare`/share token 在 I1–I3 合取模型中的位置：是否需要引入 scope？若不需要，I2『缺省拒绝』如何与其既有放行行为共存？」

### 约束（沿用上轮，重点重申）

- **不掺入解决方案设计**：不选库、不定表结构、不写 scope 字符串、不设端点路径。
- **BDD 标题严格 `#### BDD-NN:`**，编号连续。新增 CSRF 用 **BDD-45**（追加，不重排）。
- **禁止**在正文出现完整 `[NEED_CONFIRM]` 字面串（BLOCKER-7 已说明）。
- **`reviewed_bdds` 不由你写**——那是 review 的字段。但新增 BDD-45 后 BDD 总数变 45，评审轮会重新核对。
- **结论要落盘到 `P1-progress.md`**（追加，不覆盖），逐条记「BLOCKER-N 已修 + 怎么修的」。
- 完成后必须跑：`check-frontmatter.py`（须 exit 0）+ `check-pruning.py`（须 exit 0）。**`check-gate.py P1` 此时仍会 exit 1，因为 `P1-review.md` 还是 needs-revision——这是预期的，不要试图改 review 文件让它变绿。**

### 输入文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-review.md`（修复清单源头，必读全文）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（修订对象）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P0-brief.md`（上游，核对不越界）
- `{project_root}/AGENTS.md`、`{AGATE_WORKSPACE}/agents/project.md`
- 源码按需（复核 W-2 行号、BDD-32 现状、`.well-known` 中间件）：`backend/peekview/main.py`、`backend/peekview/services/entry_service.py`、`backend/peekview/services/share_service.py`、`backend/peekview/models.py`

### 产出

`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（就地修订）
+ `P1-progress.md`（追加逐条修复记录）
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
## 主 Agent 已亲自复核的事实（你可直接依赖，但仍建议自己抽查）

| 断言 | 主 Agent 实测方式与结果 |
|---|---|
| BLOCKER-7 成立 | 复制任务产物到 `.agate-tmp/gate-probe/`，把 `P1-review.md` 的 `status` 改 `approved`、`agent` 改 `requirements-review` → `check-gate.py P1` **exit 1**，报「不合规的 NEED_CONFIRM 标记格式」；再把两处 `[NEED_CONFIRM]` 改成 `[NEED_CONFIRM-PROSE]` → **exit 2**。`grep -c "\[NEED_CONFIRM\]"` 在 `P1-requirements.md` = **2**（`:677`、`:862`） |
| BLOCKER-6 的项目事实 | `VERSIONS.json` 键 = `['peekview', 'mcp_server']`；`frontend-v3/package.json` name = `peekview-frontend-v3`；`packages/mcp-server/package.json` name = `@peekview/mcp-server`；`Makefile:373-377` 的 ship 判定只有 `PV_CHANGED`（`backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json`）与 `MCP_CHANGED`（`packages/mcp-server/`）两条 |
| BLOCKER-5 的机制事实 | `check-tdd-red.py` 全文**无** `change_type` / `refactor` 分支（P3 端跳过红灯纯靠卡片约定）；`check-gate.py` P6 的 refactor 分支在 `requires.results: true`（本任务 level-2 契约）下**被结构化判据提前 return 绕过**。⇒ 该字段当前不会卡 gate，但语义错误 + 与 §8.2 矛盾，仍须删除 |
| `.well-known` 中间件行为 | 评审实跑发现：设 `PEEKVIEW_SERVER__API_KEY` 后 `.well-known/*` 在中间件层即 401。主 Agent **未独立复跑**，但代码路径（`main.py` 全局 API key 中间件放行面）与之一致，采信 |
| `samesite` 现状 | 4 处 `samesite="lax"`；`grep -rniE "csrf|xsrf"` 三处 src = 0 命中（评审实测，主 Agent 抽查一致） |
| 测试基线 | 后端 `make test-quick` = **1223 passed, 3 skipped, 0 failed**（exit 0）——主 Agent 亲跑 |

## 未验证断言（你若据此下结论须自行核实）

1. 评审的 **`is_admin` 逐文件分布**（称总量 103 成立但 7 文件有 ±1~5 偏差，漏列 `auth.py`3 / `share_service.py`6 / `api/apikeys.py`1）：主 Agent **未复算逐文件分布**。W-1 未列入必修，但若你要动 §4.5，须自己重新统计。
2. 评审称 **`require_admin` 测试数实测 13**（P1 写 8）：主 Agent **未复核**。改之前请自己 grep。
3. 评审对 **BDD-22 双出口**的判断：主 Agent 读过原文，确认 Then 确有"允许其他凭证成功"与"不得成功"两处表述，**判断成立**；但拆成 22a/22b 还是改写单出口，由你定。
4. **BDD-45（新增 CSRF BDD）的具体判据强度**：主 Agent 只给了方向（不得仅以 SameSite 算通过），具体可执行断言由你设计并可被 P6 二值判定。
5. **探测脚本落地路径**（BLOCKER-1 修法 ①）：主 Agent 建议 `backend/tests/tools/` 或 `scripts/`，但**未验证**该路径是否会被测试框架的收集规则扫到、或是否触发 `check-platform-assumptions.py` 等门禁。落地前请自己确认，并注意项目 `.agate-tmp` 之外的路径会进 git、须遵守项目 lint/格式化。
</objective_info>
