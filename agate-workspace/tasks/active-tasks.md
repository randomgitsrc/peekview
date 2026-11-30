# 任务看板 (Task Board)

> PeekView 项目任务管理主文件
> **核心原则**：所有任务必须走 [agate](https://github.com/randomgitsrc/agateon) 流程（P0-P8），每个阶段有文件产出
> **位置**：`agate-workspace/tasks/` 目录下每个任务一个子目录
> **任务编号**：`TPV{编号}`（项目代号 PV = PeekView，agate v0.40.0 起强制 `^T[A-Z]{2}\d+$` 格式）。已完成任务保留旧编号 `Txxx` 不变（历史记录）

---

## 活跃任务

| 编号 | 任务名称 | 状态 | 阶段 | 优先级 | 依赖 | 创建日期 | 更新日期 |
|------|----------|------|------|--------|------|----------|----------|
| TPV0096 | e2e-fixture-selfcontained | ✅已完成 | DONE | 🟡 | DEBT0010 | 2026-09-05 | 2026-09-08 |
| TPV0097 | e2e-sharding-ci（v2：注册表+CI+用例可信） | ⬜ 待开始 | P0✅ | 🟠 | TPV0096✅ | 2026-09-05 | 2026-09-14 |
| TPV0098 | e2e-local-sharding | ⬜ 待开始 | P0✅ | 🟡 | TPV0097 | 2026-09-14 | 2026-09-14 |
| TPV0099 | fullscreen-link | ✅已完成 | DONE | 🟠 | 无 | 2026-09-16 | 2026-09-29 |
| TPV0071 | docker-deploy | ⬜ 待开始 | P0 | 🟡 | T070✅ | 2026-07-24 | 2026-07-28 |
| TPV0090 | cli-remote-xdist-fix | ✅已完成 | DONE | 🟡 | 无 | 2026-08-12 | 2026-08-13 |
| TPV0091 | unicode-download-header-fix | ✅已完成 | DONE | 🟠 | 无 | 2026-08-12 | 2026-08-13 |
| TPV0092 | mcp-get-entry-fetch | ✅已完成 | DONE | 🟡 | 无 | 2026-08-12 | 2026-08-15 |
| TPV0093 | star-lifecycle | ✅已完成 | DONE | 🟢 | 无 | 2026-08-12 | 2026-08-16 |
| TPV0094 | treeview-default-expand | ✅已完成 | DONE | 🟡 | 无 | 2026-08-12 | 2026-08-15 |
| T075 | structured-data-viewer | ✅已完成 | DONE | 🟠 | 无 | 2026-07-28 | 2026-08-01 |
| T085 | render-regression-fix | ✅已完成 | DONE | 🟠 | T075✅ | 2026-08-01 | 2026-08-02 |
| TPV0077 | timeline-mvp | ⬜ 待开始 | P0 | 🟡 | 无 | 2026-07-28 | 2026-07-28 |
| T078 | read-tracking-hardening | ✅已完成 | DONE | 🟠 | 无 | 2026-07-28 | 2026-08-03 |
| T079 | interaction-consistency | ✅已完成 | DONE | 🟠 | 无 | 2026-07-30 | 2026-07-31 |
| T080 | admin-user-management | ✅已完成 | DONE | 🟡 | 无 | 2026-07-30 | 2026-08-06 |
| T081 | resizable-sidebars | ✅已完成 | DONE | 🟡 | 无 | 2026-07-30 | 2026-08-05 |
| T082 | arch-refactor | ✅已完成 | DONE | 🟠 | 无 | 2026-07-30 | 2026-07-30 |
| T083 | cjk-search-fix | ✅已完成 | DONE | 🟡 | 无 | 2026-07-30 | 2026-07-31 |
| T084 | detail-scroll-architecture | ✅已完成 | DONE | 🟠 | 无 | 2026-07-31 | 2026-08-01 |
| T086 | admin-settings-consolidation | ✅已完成 | DONE | 🟡 | T080✅ | 2026-08-06 | 2026-08-07 |
| T087 | code-linenumber-offbyone | ✅已完成 | DONE | 🟠 | 无 | 2026-08-06 | 2026-08-07 |
| TPV0100 | web-publish | ✅已完成 | DONE | 🟡 | 无 | 2026-10-01 | 2026-10-02 |
| TPV0101 | sqlmodel-datetime-compat | ✅已完成 | DONE | 🔴 | 无（来源 DEBT0019） | 2026-10-02 | 2026-10-03 |
| TPV0102 | explore-card-list-ux | ✅已完成 | DONE | 🟠 | 无 | 2026-11-10 | 2026-11-11 |
| TPV0103 | time-format-mainline | ✅已交付（hotfix，流程中止） | PAUSED | 🟠 | TPV0102（推翻其 P0 决策 1.3） | 2026-11-11 | 2026-11-11 |
| TPV0104 | viewer-correctness-hardening | ✅已完成 | DONE | 🟠 | 无 | 2026-11-24 | 2026-11-26 |
| TPV0105 | mcp-oauth-remote（PeekView 全项目 OAuth 2.1 身份层） | 🚫已作废（用户决定） | CANCELLED | — | 无 | 2026-11-28 | 2026-11-29 |
| TPV0107 | unified-auth-mcp-authorization（统一访问认证与 MCP 授权体系建设） | ✅ 完成（待 push 验 CI） | P8 | 🔴 | 无 | 2026-11-29 | 2026-11-30 |

### TPV0107: 统一访问认证与 MCP 授权体系建设（⬜ P0 完成，待开工）

**2026-11-29 立项，仅创建 Task 与任务定义，未实施开发。**

**核心命题**：不是"把不同 Token 统一成一种格式"，而是**建立正确的身份与权限关系**。后续设计必须区分四层——L1 身份认证 / L2 凭证与授权关系 / L3 用户实际资源权限 / L4 资源访问决策。现状是 L1 部分实现、**L2 基本空白**、L3 存在、L4 分散且只看 L3，**这个断层是要解决的根本问题**。

**本轮实测最重的发现**：管理员用**自己的** `pv_` API Key 可调管理端点并**实际删除用户**（`DELETE /api/v1/admin/users/{id}` → `204`）。一把为"脚本调 API"设计的 Key 等价于管理员账号密码，可执行不可逆操作。已进 D5，S1 须比较"继续用户身份映射"与"引入可限权 Key 模型"两个方向。

**两处修正 TPV0105 的绝对化表述**（不是挑旧账——基于错误表述会写出错误的验收判据）：

1. **`.well-known` 不是"永远 200 HTML"，而是按 `Accept` 头分裂**：`Accept: */*` → `200 text/html`（index.html）；`Accept: application/json` → `404 application/json`，文案是 `Entry not found: .we...`。机制在 `main.py:611`——catch-all 判 `_prefers_json` 后转 `resolve_entry_raw`，把 `.well-known/...` 当 slug 查。OAuth 客户端通常发 JSON，看到的是后者。
2. **静默降级后果窄于旧述**：`require_auth` 端点（`/auth/me`、`/apikeys`）无效凭证仍正确返 401；只有**允许匿名访问的端点**才不可区分。私有资源对无效凭证返 404 是**有意的防枚举设计**（`entry_service.py:89-104` 注释 N8），不能为区分而改 403。**这条直接决定 C8 的正确写法**——旧表述会推出"所有端点无效凭证一律报错"，那会破坏匿名访问。

**编号处置**：不复用 TPV0106。其目录已随 `55afa456` 移除、看板引用为 0、`git diff 16c5aabc` 为空，但本地 `.gate-history.jsonl` 仍留其 `task_created` 事件（哈希链）。按指令「不得擅自占用或复用编号」，新分配 TPV0107。

**规模基线**：API **58** 个 path+method（openapi 实测：entries 16 / admin 9 / teams 8 / auth 7 / root 6 / apikeys 4 / config 3 / captcha 3 / stars 2）；生产 DB 16 张表无 OAuth 表；OAuth 概念在 backend/frontend/mcp src **全量 grep 计数 0**；加密依赖只有 `python-jose[cryptography]`，无 authlib；前端 11 条路由**无 `/login`**，`/admin` 指向 `NotFoundView`。

**结构**：六大工作领域 W1–W6 / 非目标 11 条 / 可验证完成条件 **C1–C32** / 阶段 **S0–S5**（S0 现状确认强制先于 S1 设计）/ 风险 R1–R8 / 未验证断言 **U1–U14**。**risk=high**。

**架构决策（2026-11-29 用户裁定 D1/D4，brief 第八节）**：

| 决策 | 内容 |
|---|---|
| **D1 AS 形态** | **逻辑独立、部署内置**——第一阶段作为 Peekview 后端**内部独立模块**，不引独立进程、不部署 Keycloak/Ory/authentik；协议实现优先复用成熟库；保留未来独立部署可能但**不得提前引入基础设施** |
| **D4 Scope** | Grant 保留**最小 Scope**，只做**粗粒度**（如读写）；粒度**须先由「58 API × 6 MCP 工具 × 实际风险」对照表推出**，不预设细粒度；API Key 保留兼容，**不强制**引入 Key Scope，**不要求**改造成 Grant |
| **共同约束** | User 权限 / 凭证或 Grant 限制 / 资源规则**三者同时满足**（交集非并集），固化为不变量 **I1**（Scope 不能提权）/ **I2**（缺省拒绝，无 scope ≠ 无限 scope）/ **I3**（L4 不被 L2 短路） |

**D1 补充了三条可判定含义**（用户只给方向，没钉判据会导致 S1 演变成「独立 service 包 + 独立端口」，反而违反「不得提前引入基础设施」）：代码边界独立（AS 不在 `auth.py` 内）/ 不新增进程端口容器 / 状态设计上可分离。

**D4 把顺序绑死了**：「Scope 粒度由 API×工具×风险表推出」与 S0 输出物是同一件事。旧方案 TPV0105 直接定 `docs:read`/`docs:write` 时并没有这张表——这次要求先出表再定粒度。

**I2 直指 3.4 的实证根因**：现有 `pv_` 之所以能删用户，本质就是「无 scope 被当作无限 scope」。OAuth 路径若照抄这个默认值，等于把同一缺陷复制到新凭证上。

**D1 依赖侧核实（本轮实测，供 S1/D8）**：项目**无 authlib**（venv `ModuleNotFoundError`，`pyproject.toml:25-43` 无）；`pip download authlib==1.9.10` 解包后查 `authlib/integrations/` = base_client / django_client / django_oauth1 / **django_oauth2** / flask_client / flask_oauth1 / **flask_oauth2** / httpx_client / requests_client / sqla_oauth2 / starlette_client——**AS 侧只有 Flask 与 Django，无 `starlette_oauth2`/`fastapi_oauth2`**，官方文档 AS 章亦只列这两种。但 `rfc6749/authorization_server.py` 中 `flask`/`django`/`request.args`/`request.form` 各 **0** 次命中，且 `flask_oauth2/authorization_server.py` 仅 **165 行** ⇒ **协议逻辑可复用、框架适配须自写**。这与「不自研协议」不冲突，但**工作量不能按零算**，已记 U13 交 S1 评估。

**D5 被 D4 收窄**：D4 定了「本次不强制 API Key Scope」，故 D5 只能在「保留现状显式记风险」与「提供可选限权 Key」间选，**不得**推出「全面改造 API Key 为 Grant」。已写进 8.4 该行，防止 S1 越界。

**变更门槛**（用户原话）：「如果代码审计发现存在足以推翻这些选择的实际技术约束，应提供具体证据、影响和替代方案，再提出变更，而不是自行扩大建设范围。」已固化为 brief 8.5：推翻须走「证据 + 影响 + 替代方案」三件套并经用户确认。**本轮核实的 authlib 事实不构成推翻 D1 的理由**——D1 选的是部署形态，框架适配自写不改变该形态选择。

**与 TPV0105 的关系**：保留其全部文件不改，5 项不继承（架构 / 组件选型 / Token 设计 / MCP 部署假设 / Scope 划分），4 类可复用须复核，6 条教训已吸收。

### TPV0105: PeekView 全项目 OAuth 2.1 身份层（🚫 已作废）

**2026-11-29 用户决定作废。** P0 立项完成并经营两轮独立审查，未进入 P1，**无任何代码产出**（工作树未因本任务改动 `backend/`、`frontend-v3/`、`packages/mcp-server/` 任何一行）。

作废不代表调研白做——P0 期间实测出的**既有缺陷与规范约束**对将来任何涉及 MCP 认证的改动能直接复用，保留在此供查阅：

**① 最值得记的一条：现有 MCP 对新版规范而言是 passthrough anti-pattern**

> "The MCP server **MUST NOT** pass through the token it received from the MCP client." — MCP 2026-07-28 security-considerations

peekview-mcp 的 6 个工具全部经 `client.ts:39` 把客户端 token 原样转给 PeekView API，`server.ts:104` 只查 `pv_` 前缀、从不验证该凭证是否"签发给 MCP"。`pv_` key 本来就是 PeekView API 的钥匙，所以长期没人察觉。**做与不做 OAuth，这个形状都存在**；若将来接入任何遵循新版规范的下游，需改为 token exchange（RFC 8693）并认证交换端点（RFC 8693 §2.1 明文警告不认证的后果）。

**② `.well-known` 被 SPA catch-all 吞掉（真实现存缺陷）**

`main.py:598` 的 `serve_spa_catchall` 注册在所有 router 之后，只对 `api/`、`health` 前缀 404。`/.well-known/*` 会落到 `index.html`，返回 **`200 text/html` 而非 404**——比 404 更危险，客户端会当成"端点存在"然后解析失败。将来注册任何 `.well-known` 路径（jwks、内容凭据等）都必须排在 `_setup_static_files` 之前。

**③ 认证体系现状（实测，行号可直接查）**

| 事实 | 位置 |
|---|---|
| HS256，密钥 `~/.peekview/.secret_key`，与会话 JWT 共用 | `auth.py:26-28` |
| `decode_access_token` 只验签名与 `exp`，**无 `aud`/`iss`** | `auth.py:121-135` |
| `get_current_user` 优先级：header JWT > cookie JWT > `pv_` | `auth.py:146-189` |
| `pv_` key 验证后返回 `User`，权限等同登录**含 admin** | `auth.py:181-189` |
| cookie 分支无类型判别，OAuth token 塞进 cookie 会静默降级匿名 | `auth.py:158-161` |
| `_looks_like_jwt` 只判"3 段" | `api/_shared.py:85-87` |
| 全局 master key 有独立的裸 `Authorization` 分支 | `api/_shared.py:111-118` |
| 无任何 OAuth 表（生产 DB 16 张表实查） | `~/.peekview/peekview.db` |
| **`scope` 概念完全不存在**（`grep -c scope` 在 `auth.py`/`api/_shared.py` 均为 0） | — |
| `/login` 在 `FRONTEND_ROUTES` 但前端**无此路由**，登录实为 `LoginDialog.vue` 弹窗 | `main.py:25` vs `router.ts` |
| API 共 **52 条** path+method（openapi 实测：entries 16 / admin 9 / teams 8 / auth 7 / apikeys 4 / captcha 3 / config 3 / stars 2） | — |

**④ 规范侧的关键结论（若重启此议题可直接用）**

- DCR 在 MCP **2026-07-28 已 Deprecated**，官方 registry 写 "new implementations **SHOULD NOT** adopt"；CIMD 是 SHOULD（推荐路径）
- 但 **Gemini Connected Apps 需要 `registration_endpoint` 或 Play Console 手填 client id/secret**（官方二选一），不做 DCR 则 Gemini 走人工配置
- Gemini 要求 `response_types_supported` 含 `"code"`；Claude 要求 metadata 同时 advertise `"none"` 才走 CIMD
- RFC 9068 是 JWT access token 的标准 profile（`typ: at+jwt` + iss/exp/aud/sub/client_id/iat/jti）；`python-jose` 的 `access_token=True` **不校验 `typ`**，需手写
- `python-jose` 的 `jwk.construct(pub).to_dict()` **只产出 `alg/e/kty/n`**，`kid`/`use` 必须手工注入

**⑤ brief 本体**

`agate-workspace/tasks/TPV0105-mcp-oauth-remote/P0-brief.md`（1290 行，18 节，含 D1–D11 决策、33+ 验收场景、17 条未验证断言）保留在库，未删除。若将来重启，它是可用的起点；但**须先核对其中的"已验证事实"是否仍成立**（本任务作废时 PeekView 为 v0.28.0 / MCP 为 v0.12.0）。

### TPV0099: 全屏模式链接（`/{slug}/f`）

分享场景：接收者打开 `/{slug}/f` 直接进入**锁定的纯内容视图**（无 header/侧栏/移动端 chrome/元信息条，f/Escape 均无效）。三个 P0 已锁定决策：①URL 用 path 后缀（`/{slug}/raw` 先例 + 内部导航保态 + 免疫 query 剪参数，否决 `?f`）②完全锁死（用户裁决）③元信息条一并隐藏（zen 外观统一，影响现有 f 键 zen 行为——P1 确认）。实现复用现有 zen 模式，后端零改动（SPA catch-all 已放行两段路径）；与 `?share=token` 正交可组合。

### TPV0098: 本机 E2E 分片并行 + 硬等待剩余治理

由 TPV0097 v2 范围修订析出（2026-09-14）。两个子目标：①`make debug-extra PORT=8889/8890` + Playwright `--shard=x/y`，每 shard 独立实例 + 独立 DB，消除共享 debug DB 互踩（TPV0092 多实例基建现成）；shard 数按本机核数定并附实测墙钟对比 ②211 处 `waitForTimeout` 中重灾区（~90 处，mermaid/debug-server/t090/t049）由 TPV0097 处理，本任务收尾剩余 ~120 处。**与 CI 分开的理由**：分片成本模型两边相反——本地自有 CPU（多开互相抢核，宜少 shard），CI 按核计费（分片才真正缩短墙钟省钱），最优 shard 数与验收口径不同。依赖 TPV0097 的用例可信治理（红灯不清则分片绿灯无判定意义）与统一入口注册表（分片入口应复用而非另起）。

### TPV0071: Docker 部署（合并原 T071+T072）

PeekView 后端镜像 + MCP Server 镜像 + docker-compose 模板 + CI 自动推送。合并理由：共用 CI workflow / ghcr.io 通道 / VERSIONS.json 同步逻辑，compose 模板跨依赖。roadmap #34/#36/#37 统一在此 task 交付。

### T074: display_name null 修复 ✅ hotfixed

≤3 行改动 + 现有测试覆盖，直接 hotfix 不走 agate。ProfileTab.vue `trim() || null`，BDD-03 测试已绿。

### T085: 详情页渲染回归修复

T075 上线后发现的 5 个渲染缺陷：①SVG 被渲染为 TreeView（调度链 isXml 截获 isImage）；②源码视图竖向无法滚动（T084 移除 code-body flex/min-height）；③Markdown 渲染边距丢失（T084 移除 markdown-body padding）；④滚动到底端抖动（setupScrollHide 无边界保护）；⑤TableView per-page 下拉框不符合 DESIGN.md 且真实点击无法选中（原生 select + E2E selectOption 绕过真实交互）。3 个是 T084 回归，2 个是 T075 缺陷。53 BDD 全 PASS 未覆盖——根因是测试数据丰富度不足 + E2E 程序化方法绕过真实点击。

### T075: 结构化数据查看器

TableView（CSV/TSV，TanStack Table headless，复用 Pagination.vue）+ TreeView（JSON/YAML/XML，统一树节点渲染）+ 源码/渲染切换（含 Markdown 补缺口）。5 种格式富渲染 + 统一切换机制。

### T076: EntryCard 交互修复

Card `<a>` 拆分：card-body 变 div，title/username/tag 各自独立 `<a>`，修复右键复制链接混乱。Tags 可点击跳转 `/?tags=xxx` 过滤页。EntryListRow 同步修复。

### TPV0077: 时间线 MVP

entry 新增 project_slug 字段 + timelines 表。MCP publish_files 自动推断 project（git remote → cwd → null）+ listEntries 支持 project 过滤。Agent 通过 `listEntries(project=xxx)` 读取项目演进脉络，等价 git log。前端无改动（Phase 1）。

### T078: 读取追踪强化

先修探针准确性（window_key 跨 action 合并 / share channel 错误 / discover 无查询），再加聚合表（O(1) 查询）+ 扩展统计维度（by_action/by_channel/by_source）+ 原始事件 90 天清理 + admin stats 全局读取概览 + 来源分类（Referer 推断）。删 entry 时保留聚合统计（存在即合理）。display_name null 修复已由 T074 hotfix 完成，不再纳入。

### T079: 交互一致性修复

DESIGN.md §6 定义了规则但代码未遵守。①登录按钮/文案不一致→抽共享 AuthButton 组件，按规则统一 variant + 文案 "Sign in"；②用户菜单不一致→抽共享 UserMenu 组件，统一为 Settings + Logout；③Detail 页 Explore 按钮冗余→移除（logo 已覆盖）；④详情页 tag 不可点击→改用 BaseTag 组件。后端无改动。

### T080: Admin 用户管理

后端补 disable/enable + promote/demote API + CLI `user disable/enable`。前端新增 /admin 路由 + 用户管理页面（列表、禁用/启用、删除、重置密码、角色变更）。Phase 1 不含 backup/restore（保留 CLI-only）。MCP 不暴露。

### T081: 详情页侧边栏可拖拽调整宽度

桌面端 file tree 和 TOC 侧边栏固定宽度，长文件名/长标题被遮挡。加拖拽 handle 调整横向宽度，最小/最大宽度约束，宽度持久化 localStorage，移动端不适用（drawer）。

### T082: 架构重构

后端 DI 三种模式统一为 `app.state` 注入（files.py 走 service、跨 service 调用用注入实例、去掉 fallback new）。错误格式统一为 PeekError。重复代码提取（_looks_like_jwt 等 3 处）。create_entry 事务完整性修复。前端 entry store 拆分为 EntryListStore + EntryDetailStore。EntryDetailView 1003 行 god component 拆分为子组件（目标 < 300 行）。

### T084: 详情页滚动架构统一

详情页多层 overflow:auto 导致滚动容器不明确，引发 scroll-hide 失效 + padding 双层叠加 + TOC 锚点偏移三个连锁问题。统一为 content-area 唯一滚动容器，viewer 组件不抢滚动。补充 DESIGN.md §9 滚动架构决策。

---

## 已归档/降级

| 编号 | 任务名称 | 原状态 | 处理方式 | 原因 |
|------|----------|--------|----------|------|
| T061 | t032-probe-data-review | ⬜ P0 | 降级 roadmap | 已有结论（跨 Agent 读取信号极弱），3 个月后复查 |
| T074 | display-name-null-fix | ⬜ P0 | ✅ hotfixed | ≤3 行改动直接修复，不走 agate |
| T035 | ci-publish-pipeline | ⬜ P0 | 降级 roadmap | CI publish 已工作（OIDC+NPM_TOKEN），待改的只是 make publish 不上传（3 行），不需要 agate 流程 |
| T062 | entry-reference-fields | ⬜ P0 | 降级 roadmap | 依赖 T061 结论，T061 可能得出"无信号→不做" |
| T064 | storage-backend-abstraction | ⬜ P0 | 降级 roadmap | 依赖商业化决策，无触发条件 |
| T072 | peekview-docker-deploy | ⬜ P0 | 合并→T071 | 与 T071 共用 CI/发布/同步，compose 跨依赖 |
| T076 | code-search (旧编号已复用为 entry-card-interaction) | — | 降级 roadmap | 浏览器 Ctrl+F 可用，内置搜索体验好但非必要 |

---

## 已完成

| 编号 | 任务名称 | 最终版本 | 优先级 | 完成日期 |
|------|----------|----------|--------|----------|
| TPV0096 | e2e-fixture-selfcontained | 无 bump（CHANGELOG Unreleased） | 🟡 | 2026-09-08 |
| TPV0095 | team-visibility | v0.22.0 + mcp-v0.12.0 | 🟠 | 2026-09-03 |
| TPV0090 | cli-remote-xdist-fix | v0.18.6 | 🟡 | 2026-08-13 |
| TPV0094 | treeview-default-expand | v0.19.0 | 🟡 | 2026-08-15 |
| TPV0092 | mcp-get-entry-fetch | v0.20.0 + mcp-v0.11.0 | 🟡 | 2026-08-15 |
| TPV0091 | unicode-download-header-fix | v0.18.5 | 🟠 | 2026-08-13 |
| TPV0088 | e2e-test-infra-hardening | v0.18.4 | 🟡 | 2026-08-12 |
| TPV0089 | unicode-filename-link-fix | v0.18.3 | 🟠 | 2026-08-12 |
| T091 | mobile-detail-visual-polish | v0.18.2 | 🟠 | 2026-08-09 |
| T090 | mobile-detail-ux-polish | v0.18.1 | 🟠 | 2026-08-10 |
| T086 | admin-settings-consolidation | v0.18.0 | 🟡 | 2026-08-07 |
| T085 | render-regression-fix | v0.14.1 | 🟠 | 2026-08-02 |
| T075 | structured-data-viewer | v0.14.0 | 🟠 | 2026-08-01 |
| T079 | interaction-consistency | v0.13.0 | 🟠 | 2026-07-31 |
| T083 | cjk-search-fix | v0.12.3 | 🟡 | 2026-07-31 |
| T076 | entry-card-interaction | v0.12.0 | 🟠 | 2026-07-30 |
| T073 | ruff-sqlalchemy-regression | v0.11.1 | 🔴 | 2026-07-26 |
| T069 | detail-page-header-polish | v0.11.2 | 🟠 | 2026-07-26 |
| T070 | mcp-docker-deployability | mcp-v0.10.0 | 🔴 | 2026-07-25 |
| T068 | account-settings | v0.11.0 | 🟠 | 2026-07-23 |
| T067 | detail-page-framework | v0.10.1 | 🟠 | 2026-07-23 |
| T065 | login-state-bug | v0.9.5 | 🔴 | 2026-07-22 |
| T031 | cold-open-performance | v0.10.0 | 🔴 | 2026-07-22 |
| T060 | archived-visibility-auth-refresh | v0.9.4 | 🟠 | 2026-07-21 |
| T059 | markdown-extensions | v0.9.3 | 🟠 | 2026-07-20 |
| T058 | overflow-share-redesign | v0.9.0 | 🟠 | 2026-07-17 |
| T056 | prometheus-metrics | v0.8.0 | 🟡 | 2026-07-17 |
| T055 | admin-backup-export | v0.7.0 | 🔴 | 2026-07-17 |
| T054 | api-safety-idempotency | v0.6.3 | 🔴 | 2026-07-14 |
| T053 | agent-raw-discovery | P8裁剪 | 🔴 | 2026-07-13 |
| T052 | entry-detail-header-redesign | DONE | 🟠 | 2026-07-10 |
| T051 | entry-lifecycle-gaps | v0.5.4补充 | 🟠 | 2026-07-09 |
| T050 | mobile-header-diagram-sanitize-fix | v0.5.6 | 🟠 | 2026-07-08 |
| T049 | mobile-header-diagram-sanitize | v0.5.5 | 🟠 | 2026-07-08 |
| T048 | entry-lifecycle | v0.5.4 | 🟠 | 2026-07-07 |
| T047 | content-link-fix | v0.5.3 | 🔴 | 2026-07-05 |
| T045 | code-block-rendering-fix | v0.5.2 | 🟠 | 2026-07-01 |
| T044 | frontend-interaction-fixes | v0.5.1 | 🟠 | 2026-07-01 |
| T041 | html-sibling-inject-fix | v0.5.0 | 🟡 | 2026-06-30 |
| T040 | shiki-language-coverage | v0.5.0 | 🟡 | 2026-06-30 |
| T039 | explore-ui-polish | v0.5.0 | 🟠 | 2026-06-30 |
| T037 | search-content-expansion | v0.5.0 | 🟡 | 2026-06-30 |
| T036 | detail-info-completeness | v0.4.0 | 🟠 | 2026-06-30 |
| T033 | share-semantic-security-fixes | v0.4.0 | 🟡 | 2026-06-30 |
| T032 | entry-read-tracking | v0.4.0 | 🟡 | 2026-06-30 |
| T030 | frontend-interaction-enhancements | v0.4.0 | 🟡 | 2026-06-30 |
| T029 | card-list-layout-polish | v0.4.0 | 🟠 | 2026-06-30 |
| T028 | frontend-design-system-refactor | v0.3.1 | 🟠 | 2026-06-29 |
| T027 | share-link | v0.3.0 | 🟠 | 2026-06-29 |
| T026 | search-url | v0.3.0 | 🟡 | 2026-06-28 |
| T024 | landing-page | v0.2.5 | 🟠 | 2026-06-28 |
| T025 | user-page | P7 | 🟠 | 2026-06-28 |
| T023 | page-basics | P6 | 🟠 | 2026-06-28 |
| T020 | svg-codeblock-viewer | v0.2.4 | 🟠 | 2026-06-28 |
| T021 | zen-mode | P8 | 🟡 | 2026-06-25 |
| T019 | html-viewer-srcdoc-csp | P8 | 🔴 | 2026-06-23 |
| T018 | plantuml-start-markers | P8 | 🟠 | 2026-06-21 |
| T017 | theme-media-query-fix | P8 | 🟠 | 2026-06-21 |
| T016 | plantuml-rendering | P8 | 🟠 | 2026-06-20 |
| T015 | mcp-config-verify | P8 | 🟠 | 2026-06-16 |
| T014 | mcp-namespace-cli | P8 | 🔴 | 2026-06-16 |
| T011 | user-management | P8 | 🔴 | 2026-06-16 |
| T010 | apikey-local | P8 | 🔴 | 2026-06-15 |
| T009 | raw-shortlink | P8 | 🟡 | 2026-06-15 |
| T008 | mcp-stateless | P8 | 🟠 | 2026-06-14 |
| T007 | entry-raw-api | P6 | 🟠 | 2026-06-14 |
| T006 | admin-stats-cleanup | P5 | 🟠 | 2026-06-13 |
| T005 | admin-perm-fix | P5 | 🔴 | 2026-06-13 |
| T004 | captcha-wasm-root-cause | P6 | 🟠 | 2026-06-12 |
| T002 | fix-db-migration | P7 | 🔴 | 2026-06-12 |
| T001 | mcp-namespace-map | P8 | 🟠 | 2026-06-15 |

## 已取消/失败/合并

| 编号 | 任务名称 | 处理 | 原因 |
|------|----------|------|------|
| T066 | explore-card-display-config | ❌ 取消 | 范围方向反，defer backlog |
| T063 | task-category-field | ❌ 取消 | 不需要 |
| T046 | content-link-resolution | ❌ 失败 | Content-Type 返回 text/plain |
| T043 | html-inject-ux-polish | 🔀 合并→T041 | |
| T042 | html-module-script-inject | 🔀 合并→T041 | |
| T038 | csharp-highlight-description-api | 🔀 合并→T040 | |
| T022 | diagram-renderer-refactor | ❌ 回退 | P8→REVERTED |
| T003 | csp-captcha-wasm | ❌ 取消 | |
| T072 | peekview-docker-deploy | 🔀 合并→T071 | 共用 CI/发布/同步逻辑 |

---

## 状态说明

| 状态 | 符号 | 定义 | 触发条件 |
|------|------|------|----------|
| **待开始** | ⬜ | 任务已创建，P1 尚未开始 | 任务目录 + P0-brief 已创建 |
| **进行中** | 🔄 | 正在执行某个阶段 | 正在执行 P1-P7 中某个阶段 |
| **暂停** | ⏸️ | 被阻塞，等待外部条件 | 等待评审/用户确认/外部依赖 |
| **待验证** | ⏳ | 阶段完成，等待评审或验证 | P2 评审完成 / P5 验证完成 |
| **失败** | ❌ | 评审不通过或验证失败 | P2 评审 rejected / P5 有失败项 |
| **已完成** | ✅✅ | P8 发布完成 | 已生成 P8-release.md 或 bump-version |

---

## 优先级说明

| 优先级 | 符号 | 定义 |
|--------|------|------|
| 🔴 | 紧急 | 阻塞性问题/安全/数据丢失，必须立即处理 |
| 🟠 | 近期 | 影响功能发布，近期需要完成 |
| 🟡 | 中期 | 可以安排在当前迭代 |
| 🟢 | 长期 | 可以后续处理 |

---

## 任务创建流程

1. 读取本文件，找最大序号 N，新编号 = N+1
2. `mkdir -p agate-workspace/tasks/T{xxx}-{task-name}`
3. 写 `P0-brief.md`（含 frontmatter: phase/task_id/task_name/trace_id/created/status/parent）
4. 写 `.state.yaml`（phase/status/created/updated/history）
5. 在本文件"活跃任务"表添加一行
6. 如相关 roadmap 条目存在，更新其状态指向新 task

---

## 更新日志

| 日期 | 操作 | 内容 |
|------|------|------|
| 2026-11-29 | **TPV0107 架构决策定案** | 用户裁定 **D1/D4** 及三类权限隔离原则，写入 brief 第八节（8.1/8.2/8.3 已定，8.4 余 D2–D3、D5–D12 留 S1，8.5 固化不重开原则）。**D1**：AS **逻辑独立、部署内置**——第一阶段为 Peekview 后端内部独立模块，不引独立进程、不部署 Keycloak/Ory/authentik，协议优先复用成熟库，保留未来独立部署可能但不得提前引入基础设施。**为免 S1 各自理解，补三条可判定含义**：代码边界独立（AS 不在 `auth.py` 内）/ 不新增进程端口容器 / 状态设计上可分离。**D4**：Grant 保留最小 Scope、只做粗粒度（读写），**粒度须先由「58 API × 6 MCP 工具 × 实际风险」表推出，不预设细粒度**——该表即 S0 输出物，顺序不可颠倒；API Key 保留兼容、不强制 Key Scope、不要求改造成 Grant。**8.3 共同约束**：User 权限 / 凭证或 Grant 限制 / 资源规则**三者同时满足**，固化为 I1（Scope 不能提权）/ I2（缺省拒绝，无 scope ≠ 无限 scope）/ I3（L4 不被 L2 短路）——**I2 直指 3.4 实证根因**：`pv_` 能删用户本质就是「无 scope 当无限 scope」，OAuth 路径照抄即复制缺陷。**D5 被 D4 收窄**：只能在「保留现状显式记风险」与「提供可选限权 Key」间选，不得全面改造 API Key。**依赖侧核实（实测）**：项目无 authlib（venv `ModuleNotFoundError`）；authlib 1.9.10 wheel 解包查 `integrations/`，**AS 侧只有 flask_oauth2 与 django_oauth2，无 starlette_oauth2/fastapi_oauth2**，官方 AS 文档亦只列 Flask/Django；但 `rfc6749/authorization_server.py` 中 `flask`/`django`/`request.args`/`request.form` 各 0 次命中、`flask_oauth2/authorization_server.py` 仅 165 行 ⇒ **协议可复用、框架适配须自写**，不构成推翻 D1（D1 选的是部署形态），但工作量不能按零算，记 U13 交 S1。新增 U12–U14 |
| 2026-11-29 | **立项 TPV0107** | unified-auth-mcp-authorization（🔴 high）：**Peekview 统一访问认证与 MCP 授权体系建设**，仅创建 Task 与任务定义，**未实施开发**。核心命题不是统一 Token 格式，而是建立身份与权限关系——四层 L1 认证 / L2 凭证授权 / L3 用户权限 / L4 资源决策，现状 **L2 基本空白**（`pv_` 无 scope、无 OAuth grant），是本任务要补的断层。**本轮最重发现（实跑复现）**：管理员用**自己的** `pv_` Key 可调 `GET /admin/stats`(200)、`GET /admin/users`(200)、**`DELETE /admin/users/{id}`(204，用户实际被删)**——脚本钥匙等价管理员密码，进 D5 待 S1 比较两个方向。**两处修正 TPV0105 绝对化表述**：①`.well-known` 非「永远 200 HTML」，实为按 `Accept` 头分裂——`*/*` → `200 text/html`，`application/json` → `404` 且文案 `Entry not found: .we...`（`main.py:611` catch-all 转 `resolve_entry_raw` 当 slug 查），OAuth 客户端通常见后者；②静默降级后果**窄于**旧述——`require_auth` 端点无效凭证仍返 401，只有允许匿名端点不可区分，私有资源 404 是**有意防枚举**（`entry_service.py` 注释 N8），**这条直接决定 C8 正确写法**，照旧表述会推出"所有端点一律报错"进而破坏匿名访问。**编号不复用 0106**：目录已随 revert 移除、看板引用为 0、`git diff 16c5aabc` 为空，但 `.gate-history.jsonl:88` 仍留其 `task_created` 事件（哈希链），按指令「不得擅自占用或复用」新分配 0107（`git log --all` 确认从未出现）。规模基线 openapi 实测 **58** 个 path+method（此前记录 52，因统计口径含 root 6 项）；生产 DB 16 表无 OAuth 表；OAuth 概念三处 src **grep 计数 0**；无 authlib；前端 11 路由无 `/login`，`/admin` → `NotFoundView`。结构：W1–W6 / 非目标 11 条 / **C1–C32** / **S0–S5**（S0 强制先于 S1）/ **D1–D12** 留 S1 / R1–R8 / U1–U11。与 TPV0105：文件全留不改，5 项不继承 + 4 类可复用须复核 + 6 条教训已吸收 |
| 2026-11-29 | **作废 TPV0105** | 用户决定作废。P0 完成且经两轮独立审查，**未进 P1、无任何代码产出**（`backend/`/`frontend-v3/`/`packages/mcp-server/` 零改动）。作废原因属产品决策，不作技术评判。**调研结论保留**（见任务说明段）：①现有 MCP 对新版规范构成 passthrough anti-pattern——6 个工具经 `client.ts:39` 原样转发客户端凭证，此形状与是否做 OAuth 无关，将来接入遵循新版规范的下游需改 token exchange；②`.well-known` 被 `main.py:598` 的 SPA catch-all 吞成 `200 text/html`（比 404 更危险），任何新 `.well-known` 路径都须排在 `_setup_static_files` 之前；③认证体系 11 项实测事实（HS256 共用密钥 / 无 aud-iss 校验 / `pv_` 等同完整用户含 admin / cookie 分支无类型判别 / 无 scope 概念 / `/login` 死路由 / API 共 52 条）行号可直接查；④规范侧结论（DCR 于 2026-07-28 已 Deprecated 且 SHOULD NOT adopt、CIMD 为 SHOULD、Gemini 可手填替代 DCR、RFC 9068 是 JWT AT 标准 profile、jose 的 `access_token=True` 不校验 typ、`to_dict()` 不产 kid/use）。P0-brief（1290 行 18 节）保留在库未删，若重启须先核对其事实是否仍成立 |
| 2026-11-29 | 修订 TPV0105 P0 | brief 第 3 版，**两轮独立审查**（首轮 FAIL / 二轮 PASS WITH ISSUES，阻断项全修）。**首轮最严重发现不在 OAuth 流程而在下游调用**：规范明文 "The MCP server **MUST NOT** pass through the token it received from the MCP client"，而 MCP 的 6 个工具全部经 `client.ts:39` 把客户端 token 原样转给 API；上版 brief 还自相矛盾地同时要求「MCP token 调 API 必须 401」与「6 个工具都调 API」——两条成立会让所有工具失效。已新增第六节 + **D11**（RFC 8693 token exchange）+ 6.5（交换端点必须认证调用方，否则 exchange 自身成漏洞，引 RFC 8693 §2.1 原文）+ E1b–E1g。其余阻断：B2 `/auth/me` 曾被允许做 OAuth 身份解析（等于重开跨资源洞）改为一律不调用、MCP 本地验签取 claim；B3 多 `resource`→多 audience（RFC 8707 §3）新增 3.2.1；B4 TTL 1h 与「无 refresh」自相矛盾（1h≠每天一次）改 12h 并显式记录泄露窗口；B5 路由 45→**52**（openapi 实测，11 纳入+41 排除，逐模块对账）；B6 JWK `to_dict()` 不产出 `kid`/`use`（上版误记）修正 V8 + 新增 7.5（RFC 7638 指纹轮换）。**自我纠正两处过度断言**：Gemini 非「DCR 实质强制」（官方给 Play Console 手填替代）；「规范对 token 格式无规定」应为「不强制但以 RFC 9068 为推荐」。采用 **RFC 9068**（`typ: at+jwt` + iss/exp/aud/sub/client_id/iat/jti），不自造 `token_use`；新增 9.1.1 记录 Gemini「不轮换 refresh」与 MCP「公共客户端 MUST 轮换」的真实规范冲突。清理 8 处残留矛盾（D8 利弊、U10、D2 路由数、「TTL 短」、死引用×4、E0 计数）。**risk=high**（已知风险 5→7 项，首项为 passthrough） |
| 2026-11-28 | 立项 TPV0105 | mcp-oauth-remote——**PeekView 全项目 OAuth 2.1 身份层**（PeekView 后端 AS + PeekView API RS + peekview-mcp RS；用户澄清 OAuth 覆盖两产品，非常规单产品特性）。**9 条现状缺口全部现测**：MCP 的 401 无 `WWW-Authenticate`（发现流程第一步即断）、MCP 无 PRM、PeekView 无 AS 元数据、**`.well-known/*` 被 SPA catch-all 吞成 `200 text/html`**（`main.py:598` catch-all 在全部 router 之后；返回 200 HTML 比 404 更危险）、无 OAuth 表、**无 scope 概念**（`grep -c scope` 在 `auth.py`/`api/_shared.py` 均为 0）、`decode_access_token` 不验 `aud`（`auth.py:121`）、**`/login` 在 `FRONTEND_ROUTES` 但 `router.ts` 无此路由**（登录实为 `LoginDialog.vue` 弹窗）、`express-rate-limit` 非直接依赖。**架构裁决**：AS 必须在 PeekView 后端（账号/JWT/登录态/captcha 所在 + 同 origin 复用 Cookie），故 Node 的 `mcpAuthRouter` **在本项目用不上**——它是 express 中间件，AS 端点需手写 FastAPI，加密复用已在 `pyproject.toml:36` 的 `python-jose[cryptography]`（venv 实测 3.5.0 + `jose.jwe` 可用）。**最有价值复用**：`mcp-server/src/client.ts:131` 的 `validateToken` 本就反查 `/api/v1/auth/me`，后端 `get_current_user` 接受 OAuth token 后此路径原样可用，MCP 零验签代码。**公网可达性按用户澄清归入部署侧要求**（brief 第八节），不是开发前置——回环可验证（SDK 对 localhost 豁免 HTTPS）。八决策（双模式/pv_ 不变、scope 只在 claim、授权页新建、.well-known 前置、命名空间待裁、token 形态 A|B 待裁、PKCE S256、不发 refresh）；排除 refresh_token/撤销页/反代/改 DSH/scope 落库。**risk=high**，6 条未验证断言已登记 |
| 2026-11-26 | 完成 TPV0104 | viewer-correctness-hardening → **v0.28.0**（peekview minor 0.27.1→0.28.0，tag `v0.28.0` 在位、PyPI 已发）。P0–P8 全走 + P6.5 judge **54/54**；**54 条 BDD 全 PASS**；14 条 CHANGELOG 条目（新增 3 / 变更 7 / 修复 4）。实际交付 8 项规划内 + **7 个 P4/P5 期间新发现的深度缺陷**：注入预算字节/字符记账错配（实测 12 个中文 CSS 产出 **23 MiB**，预算 8 MiB 的近 3 倍且自报无跳过）、`İ`(U+0130) 劈裂 `</body>` 致跳过清单落到 body 外、`not_injectable` 项缺 `file_id`、标题锚点冲突（`## foo`/`## foo`/`## foo-1` 前者同时得 `foo-1`）、切 entry 时 `?file=` 被忽略（Router 复用组件）、快切竞态（慢请求覆盖新页面）、5 条读路径文件顺序不确定。新增 `default-file.ts` / `file-bytes.ts` / `useEntryDetailUrlSync.ts` / `docs/architecture/html-preview-security-modes.md`。**状态修正**：任务板此前停在「READY，未 bump/未 tag」与实际不符，已转 DONE 并补 history |
| 2026-11-24 | 修正 TPV0104 概念错误 | 用户指出：`firstFileId` 与 `file` **不是一回事**。此前误当同一参数的两种拼写并让 P1「二选一」——实测二者机制不同：`firstFileId` 是**一次性种子**（`EntryDetailView:238` 加载完即 `router.replace({query:{}})` 清除、页内切文件从不更新、刷新即丢），`file` 要求**持续态**（刷新保留 / 切换同步 / 切回默认才移除）。**不是改名是机制替换**。另补充实测：`share` 能「消费即清」是因 `isShareActive` 读服务端返回的 `shareContext`，有上下文兜底；`file` 无此兜底，照抄即丢。已写 §7.4.1 专节 + 改写冲突表第 1 行 + 修 5 处表述 + 新增 1 条 BDD（`?file=` 加载后必须仍在 URL）。BDD 44→45 |
| 2026-11-24 | 再扩展 TPV0104 | 合并 `docs/notes/issues-20261124-1612.md`（增加全屏阅读入口）——与 1553 **互补**：1553 定 URL 语义与默认入口，1612 补上「普通页 → 全屏」的操作入口（1553 §4.1 假设的现有入口实测不存在）。决策 7.3 改为**确定新增按钮**：位置优先 Header 工具区、图标 `Maximize` + 文字「全屏阅读」、桌面移动端均可发现；五条禁止项（不得只放文件树 / 不得每文件一个按钮 / 不得加选择器 / 不遮挡内容 / 不得假定 `files[0]`）。BDD **40→44 条**。**P1 待定项收敛为一个**：参数名 `file`（文档方案，URL 契约变更）vs 保留 `firstFileId`（零迁移） |
| 2026-11-24 | 范围扩展 TPV0104 | 合并 `docs/notes/issues-20261124-1553.md`（多文件默认入口与全屏文件定位完整设计）：V-01 从一句话升级为**决策 7** 完整闭环——默认入口三级优先级（根 README.md > 根 index.md > 稳定排序首个）+ `?file=` 深链（`/{slug}?file=123`、`/{slug}/f?file=123`）+ 全屏文件定位 + URL 状态同步（`router.replace`、切回默认文件移除参数、`file`/`share` 互不误删）。BDD **19→40 条**。**四处与现状冲突已实测**：①参数名现状 `firstFileId` vs 文档 `file` ②**详情页无全屏按钮**（仅 `f` 键，文档 4.1 前提不成立）③清 query 一锅端会误删 `file`/`share` ④卡片/列表无条件传 `files[0].id` 绕过 resolver。选项 7→8，参数名与全屏入口形态待 P1 定夺 |
| 2026-11-24 | 立项 TPV0104 | viewer-correctness-hardening（🟠）：Viewer 正确性与资源边界加固 7 项（来源 `docs/notes/issus-20261124-1429.md` 的 V-01~V-08，本仓在 `9a47df77` 逐条复验：7 项成立）。三批：①正确性（V-02 目录与正文 ID 单一来源 / V-01 默认入口轻量策略 / V-04 截断态隐藏表头控件）②资源边界（V-03 CSV 提前终止 / V-06 注入总预算 / V-07 超限显式反馈 / V-08 字节数判断）③安全（V-05 只记录策略不改 CSP）。明确排除 `is_primary` schema（roadmap #57）、Web Worker、CSP 默认收紧。**含一次自我更正**：V-04 主 Agent 初判"已修复"错误（误把底部 `.table-controls` 的 v-if 当表头控件），用户指出后复核确认表头 `.th-sort-btn`/`.th-filter` 无 v-if、截断态 tbody 走 `parsed.rows` 而非 `pageRows` → 排序过滤与显示数据脱钩，已写 `docs/reviews/v04-truncated-header-controls-20261124.md` |
| 2026-11-11 | 完成 TPV0103（**中止 agate 改 hotfix**） | time-format-mainline：时间主显 `2026/11/10 GMT+8 17:43:00` → `2026/11/10 17:43`（去时区偏移、去秒），tooltip 三段保留。**流程复盘（用户第 4 小时质疑触发）**：生产代码仅约 3 行，却走了 P0→P2、P1 阶段 **3 小时 / 4702 行 markdown / 四轮评审（3 次打回）**；中止后实际交付 **约 30 分钟**。**三层根因**：① agate 的 hotfix 判据（≤3 行 + 现成测试覆盖）**不设中间档**——本次测试需改（8 处断言反转）即判"不满足 hotfix"→ 被迫全流程 ② 主 Agent **把"判据严谨性"当成目的本身**，将"P3 写测试的注意事项"升级为"需求基线核心议题" ③ 深层：主 Agent **三次给出未经验证的结论**（正则判据 / `long` 三变体在同一次推理里前后矛盾 / `hour12` 方向），**流程成本真正来源是结论不可靠需三轮评审兜底，不是 agate 要求严**。**唯一沉淀**（4 轮评审换来的 5 条硬约束，已写入 retrospective.md）：① 不用文本特征反推实现参数（`timeZoneName` 6 种取值中 3 种输出与正确形态**段数完全相同**）② 判据用「与参考输出逐字符相等」 ③ 参考值与实现须**显式同源**（Playwright `test.use({locale})` 只改浏览器不改 Node 进程）④ **`TZ=UTC` 必须单独跑**（本机宿主恰是上海 + `ci.yml` 不跑 vitest = 本地绿他机红）⑤ `hour12:false` 的错误**只有 `en-US` 抓得住**。交付验证：前端全量 **1456 passed / 0 failed**（`TZ=UTC` 下同样全绿）、E2E **61 passed / 0 failed**、typecheck/lint 通过 |
| 2026-11-11 | 立项 TPV0103 | time-format-mainline（🟠）：**修正 TPV0102 引入的时间主显格式** —— `2026/11/10 GMT+8 17:43:00` → `2026/11/10 17:43`（去时区名、去秒），时区信息全部留在悬停 tooltip（保持 `just now · 2026/11/10 17:43:00 GMT+08:00 · Asia/Shanghai`）。**本质是推翻 TPV0102 P0 决策 1.3 的「强制带时区名」**：用户看到 v0.27.0 实际效果后质疑「这样的 GMT+8 应该出现在普通用户界面么？为什么其他网站都没有这种表达？」→ **质疑成立**，三条理由：①「消除歧义」前提不成立（主显由浏览器时区决定，就是用户本地时间，无歧义）②「无需配置」不构成选择理由（所有方案共有，无区分力）③ `GMT+8` 是机器可读格式（ISO 8601/HTTP header 需要偏移因为在无上下文下传输），用户界面有浏览器时区这一上下文故成噪音 —— 业界 GitHub / Gmail / Twitter 主显均不带偏移。**我的错误性质**：把信息完备性（机器可读要求）套用到人读界面，且未对标任何真实产品就定了硬要求。**不走 hotfix**：T074 先例判据是「≤3 行 + 现成测试覆盖」，本次生产代码虽约 3 行（`formatFullDate` 少传两个参数），但 **5 个测试文件 26 处断言正是在断言 `GMT±N`/秒级**（改格式即改判据），hotfix 会变成「自己改标准 + 自己判通过」，且需重建 BDD-01/03/04/26 判据 + 记录决策推翻。risk=low（纯前端展示层、无 schema/API/权限变更）、`follows_existing_pattern`（`useRelativeTime` 结构不变）、`ui_affected: true`。**已实测输出**：`zh-CN` → `2026/11/10 17:43`（对 `/GMT|UTC|[+-]\d/` 无命中）、`en-US` → `11/10/2026, 05:43 PM`（12 小时制，建议不加 `hour12:false` 以免覆盖 locale 习惯）。范围严格：不改 `formatTooltip`、不改相对时间逻辑、后端零改动 |
| 2026-11-11 | 完成 TPV0102 | explore-card-list-ux（🟠）：四项 UX 修正 + 一个破坏性变更，**P0–P8 全走无裁剪**。`bump_type: minor`（`delivery.method: release-notes` / `debt_check: reviewed`；`check-gate P8` exit 2）。**交付**：① 时间主显绝对时间 + 时区偏移，悬停给「相对 · 绝对 · IANA 名」，四处统一，tooltip 为真实 DOM 元素（自定义元素是唯一可断言形态）② 文件数 `0`/`1` 不显示、`2+` 显示 ③ 可见性入口由单按钮改下拉（Public / Private / Team▸ 子菜单，升 Public 二次确认，失败回滚，切 Public 吊销 share 时有 warning），四处统一 ④ 0 文件详情页专用空态 ⑤ **破坏性变更**：API/CLI 的 13 个 datetime 字段补 `Z`（`UtcSerializeMixin` 通配 `when_used="json"`，16 类/34 字段覆盖，表模型零污染）。**验收**：30 条 BDD 全 PASS、证据 93 文件（47 截图 md5 零重复）、vision 24 份 blocker 全 0、**P6.5 judge 独立复核 30/30**。**机制产出（本任务最大价值）**：subagent **四次纠正主 Agent**——① analyst 否决 `new Date(本地化文本)` 反解（ja-JP→NaN）② architect 补出 `tail -30` 截断 traceback 根因 ③ eng-review 纠正「假绿」归因（`agate_common` 强制 pipefail）④ P7 纠正 DESIGN_GAP 计数（**13 非 18**，宽松 grep 混入 4 个小节标题 + 1 个表格引用）。共性根因 = **我在「客观查证信息」里混入未核对权威源的推断** → 已固化为三条判据写入 retrospective。另纠正 2 起自检失误：`sleep` 轮询 subagent（应结束本轮等通知）、`; echo $?` 取到管道退出码致 `exit 2` 误读。**协议层缺陷（建议报上游）**：`check-changelog.py` 右边界正则不含全角 `）`，**全仓 12/12 历史 task_id 皆 exit 1**——本任务拒绝改 CHANGELOG 凑绿灯。`[PROD_NOT_TOUCHED]` |
| 2026-11-11 | P7 完成 TPV0102 | 一致性检查通过（`check-gate P7` **exit 0**，成对声明聚合判据）。**DESIGN_GAP 13 条全部配对**（DG1~DG13，真实分布 4/3/3/2/1）；**SCOPE+ 2 处均 resolved**（SP1 两 t031 spec 的 BDD-7 连带更新 / SP2 CHANGELOG 第 4 条文档连带面，均不改功能语义、无需回补 P1），P1 已补 `scope_resolved`×2。`blocker_count=0` / `deviation_critical_count=0` / `deviation_count=2`。**一处主 Agent 自纠**：我在派发单给的「18 条 DESIGN_GAP」是宽松 `grep -c "\[DESIGN_GAP"` 的假阳性（含 4 个小节标题 + 1 个表格引用），subagent 指出后经我亲自复核确认**权威口径 13 条**（`agate_common.count_design_gap(allow_blockquote=False)`）；subagent 还纠正了两处枚举（verdict 应为 `accepted\|rejected\|followup`、basis 应为 `in_bdd\|out_of_scope\|followup:DEBT<n>`）——**教训：给 subagent 的 schema/枚举须从脚本源码核对**。**4 条既有债+判据瑕疵记入 findings**（F1 卡片标题与 hover 操作区重叠，已减轻 121px / F2 `BaseBadge` label setup 期求值致 stale / F3 BDD-25 后半条对有文件 entry 不可测 / F4 P2 VC-5 `<=2px` 几何不可满足），均非本任务缺陷。**F6 影响 P8**：`P4-implementation.md` 的 `packages` 只写 `[peekview]`，而 P1/P2 是 `[peekview, frontend-v3, docs]` —— **P8 bump 范围须以 P1/P2 的三包为准**。CODE-MAP / `decisions/` 均不存在 → 按卡跳过 |
| 2026-11-11 | P6 完成 TPV0102 | 验收通过（**30 条 BDD 全 PASS / 0 FAIL**；三 gate 亲跑全绿：`check-p6-format` exit 0 / `check-gate P6` exit 2（结构化 results D1–D10 通过）/ `check-p6-evidence` exit 0 / `check-p6-provenance` exit 0）。**证据**：93 文件（47 截图最小 8778B、**md5 重复 0**、无 <100B 凑数）、**vision 24 份 blocker_count 全 0**（抽查确认为真实模型调用 `xrouter/nx-vision`，非伪造）、残留检查 entry 残留 **0**（另清理 7 个 E2E 用户 + 1 个临时 team，复检恢复 seed 基线）。**主 Agent 裁决两处特殊处置合规**：① **BDD-28 首轮 vision blocker** —— verifier 用 DOM `Range` 逐行字形盒量化（16 卡逐卡 `overlapNow` vs `overlapPreTask`）证明是**既有视觉债**（pre-task `.card-actions` 60px 覆盖 332px → 本任务换 16px icon 后 48px 覆盖 211px，**减少 121px**）且不在任何 BDD/VC 判据内；第二轮同时修正采集条件（移开鼠标 + 重开菜单 + 1440×900）而非放宽判据 ② **BDD-12** 审计脚本默认路径在 verifier 命名空间不可达（`exit 2` SKIP），改走「API 导出全量 23 行 → 同 schema 副本 → **同一脚本** `--db`」+ 独立复算，`direct_exit=2` 原样留档，**未降级验证**。**登记 2 条既有债待 P7**：卡片长标题被操作按钮覆盖（既有，本任务已减轻 121px，最坏仍 34px）/ `BaseBadge` 的 label 非 computed |
| 2026-11-11 | P5 完成 TPV0102 | 技术验证通过（7 条 `gate_commands` 全部执行、无挑跑；**本任务引入失败 = 0**；`check-gate P5` exit 2）。**结果**：`make test-quick` 1205 passed / 1 failed（预存）；`make test-frontend` 1456 passed / 0 failed；**`P5_e2e`(tpv0102) 61 passed / 0 failed（真跑）**；`P5_e2e_legacy`(team-visibility) 6 passed / 2 failed；lint / typecheck / `P5_fitness` 全 0。**主 Agent 亲自裁决 `P5_e2e_legacy` 的 2 failed**：非本任务引入——`proj-a` 由 TPV0095-P3(`7586cc1a`) 引入、seed 中 0 命中；本任务 spec 用 `createTeam()` 动态建团队从不依赖它。verifier 指出的"变红由本任务带来"性质是**暴露而非引入**：P4 前该用例是 `if ((await teamCard.count()) > 0) {…}`，`proj-a` 不存在致 `count=0` 使断言**静默跳过 = 假绿**，本任务按 P2 §6.4 拆守卫 + 加 `toHaveCount(1)` 前置才把缺口暴露成真红——拆假绿守卫本身是既定要求。两条失败均停在 `:157 toHaveCount(1)`，**从未走到** `visibility-toggle` 断言。**known-failures.md 登记 2 条**（#1 沙箱 `~/.peekview/` 只读 / #2 `proj-a` fixture 缺失）。环境由主 Agent 统一准备（`:8888` health 200 + seed，每次 E2E 前探活），生产 `:8080` 全程 000 |
| 2026-11-11 | P4 完成 TPV0102 | 代码实现通过（5 批 + 2 轮修复 + 3 轮评审；双评审 **2/2 approved**、组长转抄 **26 条约束**；`check-gate P4` exit 0）。**交付**：后端 UTC 序列化契约（`timefmt.py` + `UtcSerializeMixin` 通配 `when_used="json"`，16 类/34 字段）、前端 `TimeDisplay`/`VisibilityMenu` 两个新组件 + `visibility-options`/`visibility-target` 纯函数、Explore 与详情页挂载、0 文件空态、CHANGELOG + upgrading 破坏性变更节。**主 Agent 亲跑验收**：E2E `tpv0102` **61 passed / 0 failed**、前端全量 **119 files / 1456 passed / 0 failed 且无 `Errors` 行**、typecheck/lint/check-docs 全绿。**本阶段两次纠正 subagent 结论**：① rev1 把 8 项 E2E 红定性为「既有失败」——对照基线选错（只还原 rev1 的 4 处 CSS，无法排除前四批；且那 5 条 spec 全是本任务 P3 新写、本任务前不存在），主 Agent 亲起 `:8888` 实跑 8 failed/52 passed + 截图定位真因（`.card-meta-text` 缺 `flex-wrap` 致 `2 files` 溢出卡片右边界）② 全量 vitest 报 `Errors 1 error` 而 `Tests 1456 passed`——只看 passed 计数会漏 unhandled rejection，已修 `EntryDetailView.vue` 的 `authState?.value`。**转 P7 的 3 条判据瑕疵**：BDD-25 后半条对有文件 entry 不可测（`loadEntry` 恒选 `files[0]`）/ P2 VC-5 的 `<=2px` 基线几何不可满足 / `.entry-detail{overflow:hidden}` 潜在裁剪祖先。DESIGN_GAP **13 条 + SCOPE+ 2 条**待 P7 逐条配对 |
| 2026-11-10 | P3 完成 TPV0102 | TDD 测试设计通过（12 文件 / **112 用例**：pytest 20 + vitest 30 + E2E 62[31×2 project]；**BDD 01-30 全覆盖无遗漏**；`check-tdd-red.py` **exit 0 = B 类真红灯**、`check-gate P3` exit 2、`check-platform-assumptions` 0 命中）。**test-designer 用桩反证红灯真伪**（方法论可复用）：注入伪 `peekview.timefmt` + `UtcSerializeMixin` + 把 16 个叶模型换基类后，后端 20 用例 **18 passed**，剩 2 个恰是 P4 真实缺口（`client.py` 未换 `parse_iso`、CLI `--json` 仍 naive）→ 证明红灯确因"实现未写"而非"测试写错"。过程中修掉 3 处**测试自身缺陷**（1 处与 P2 冻结的 `parse_iso` 契约矛盾、1 处空断言恒真、2 处与 §3.5 契约耦合过紧）。文件名精确匹配 P2 冻结契约（`test_utc_serialization.py` 供 `P5_fitness` 的 `-k mixin_not_in_table_mro`；`e2e/tpv0102-explore-card-list-ux.spec.ts` 供 `P5_e2e`）。**预存失败已定性**：`test_cli_remote::test_config_set_remote_api_key` 因沙箱 `~/.peekview/` 只读必红（P2 C-20 已登记），非本任务引入 → P5 须登记 `known-failures.md` |
| 2026-11-10 | P2 完成 TPV0102 | 方案设计通过（`candidate_count=7`，3 决策点；双评审 **2/2 approved** + 组长汇总；`check-gate P2` exit 2）。**方案**：A2（叶响应模型 `field_serializer("*", when_used="json")` 通配 + `UtcSerializeMixin`）+ B1（新建 `VisibilityMenu` 组件，复用 `OverflowMenu` 的 a11y 惯例而非组件本体）+ C2（自定义 DOM tooltip + `visibility` 切换）。**三轮评审闭合**：首轮双打回（eng 4 阻塞 / design 20 项缺陷 5 高级别）→ rev1 → eng approved、design 又发现 N-1~N-5 → rev2 → design approved（N-3 改判）。**关键最小验证**：BDD-02/03 的 tooltip 只有自定义 DOM 元素可断言——原生 `title` 属性与 CSS `::after` 的 Playwright `getByText` 命中均 **0**，且 `opacity:0` 的 `isVisible()` 仍为 true（会破坏 Given/When 区分）。**gate_commands 冻结**（P2 是唯一窗口）：`P3` 必须 **`--tb=short` + `P3_formatter: pytest.sh` + 无 tail**（三件事缺一即 A 类假红；主 Agent 四格矩阵 + architect 深层根因共同定案）；`P5_e2e` 写死 `e2e/tpv0102-explore-card-list-ux.spec.ts` + `P5_e2e_legacy` 独立 key + 两者 **900s**（> runner 内层 600s）。**本阶段三次由 subagent 纠正主 Agent**：① analyst 否决 `new Date(本地化文本)` 反解（ja-JP→`NaN`、de-DE→错月份）② architect 补出 `tail` 截断根因 ③ eng-review 纠正「假绿」归因（`agate_common.py:755-766` 强制 `set -o pipefail`，管道退出码取左侧失败码）。组长转抄 **23 条执行约束**（C-1~C-23）给 P4/P5/P6 |
| 2026-11-10 | P1 完成 TPV0102 | 需求基线通过（**30 条 BDD**、0 NEED_CONFIRM、4 SUGGEST 全采纳；`check-gate P1` exit 2）。**评审两轮闭合**：首轮 `needs-revision`（3 BLOCKER + 1 MINOR + 1 WARNING）→ analyst rev1 五项全修 → 复审 `approved`（3 BLOCKER 全解决、上轮通过项 8 类未破坏、3 条 INFO 非阻塞）。**三个 BLOCKER 均为"验收条件在项目自身环境下必然假 FAIL"**：① BDD-02 要求 IANA 时区名「形如 `Area/City`」，实测 `TZ=UTC` 下 `resolvedOptions().timeZone` = `"UTC"`（无斜杠）→ CI 必然假 FAIL，改判据为「等于运行时解析值」② BDD-04 硬编码 `17:43:00`，实测 `en-US` 下输出 12 小时制 `05:43:00 PM`，而 `playwright.config.ts` 未设 `locale`（默认 en-US）→ 必然假 FAIL，且与 I-11 矛盾 → Given 固定 `zh-CN` + 新增 I-24 做「产品语义 vs 判定手段」层次切分 ③ P0 决策 3 的 5 个可见性转换只有 2 个有 BDD，缺的 3 个含本次头号新能力「Private → Team A」→ 补 BDD-27/28/29（每条断言 `is_public`+`team` 两字段）。**analyst 两处独立发现优于主 Agent 给的方案**：否决「用 `new Date(本地化文本)` 反解绝对时刻」（实测 ja-JP → `NaN`、de-DE → 错月份，会引入假 PASS）；AST 实测补出 m1 判据必须排除**被 table 模型继承**的 `EntryBase`/`UserBase` 才命中 15 类/31 字段。**主 Agent 自报错误一处**：dispatch-context 给了两条未验证的 seed 事实（image-gallery「现成 0 文件素材」/ 三团队「均为 backend-solo」），analyst 实测否证后归因错指 P0，已双向更正（`seed-debug.py:183-185` 对 `if not files` 直接 SKIP → 0 文件 entry 须 HTTP API 现造） |
| 2026-11-10 | 立项 TPV0102 | explore-card-list-ux（🟠）：Explore 卡片/列表四项 UX 修正——①时间改绝对时间且强制带时区名（靠浏览器时区，悬停双显相对+绝对）②文件数 0/1 隐藏、2+ 显示 ③可见性单按钮改下拉（Public / Private / Team 子菜单，抽 `VisibilityMenu` 三处复用，升 Public 二次确认，当前项不出现、无团队则不渲染 Team）④0 文件 entry 详情页空态。用户可见改动 → CHANGELOG + P8 bump。risk=medium（含权限边界、三处复用，且 naive-UTC 时间解析有偏移风险）。明确排除主文件语义（roadmap #57）与 `/f` 多文件指定（roadmap #58） |
| 2026-09-29 | P6 完成 TPV0099 | 验收通过（**19/19 PASS / 0 FAIL**；`check-gate P6` exit 2 + `check-p6-evidence` exit 0 + `check-p6-provenance` exit 0 + `check-p6-format --fix` exit 0）。**证据**：`P6-evidence/` 52 文件 / 1.5MB（19 断言 JSON + 14 截图 + 14 vision 原始输出 + 3 日志 + manual-review + 判据对照）；14 截图 **md5 唯一 14/14**、全 >1KB；`vision-reports/` **14 份 blocker_count=0**；19 条 PASS 中 10 条带 vision 引用、4 条带 manual-review。**四条硬约束全落实**：① BDD-1/2/3 钉定 `dsh-architecture` 非归档 seed ② **BDD-3 判据三态负向对照闭环 0/3/1**（每态独立截图 + vision 引用，非“只验①”）③ BDD-10 认证配对 + **服务端 slug 清理**（删除后 alice 复查 404）+ 三态 `[false,false,true]` ④ 双视口显式 `test.use({viewport})` 钉定 1280x800 / 390x844。**残留检查**：`per_page` 分页扫全量 22/22 → `e2e-` 残留 **0**。**vision 报 3 处质疑全部 DOM 溯源澄清**（均为可解释偏差，无 blocker）：BDD-14“元信息条可见”实为正文 blockquote、BDD-16“顶部状态栏”实为正文滚动经过、BDD-15“无 Fullscreen 按钮”实为按钮字形「⧉」无文字。**gate 拦截根因在主 Agent 派发产物**（格式样例行落在 CARD 块外被审计 2 判预判，该审计不剥离围栏代码块）→ 已修并复验 exit 0 |
| 2026-09-28 | P5 完成 TPV0099 | 技术验证通过（`P5-test-results/` 三件套 + 截图证据；`check-gate P5` exit 2）。**gate_commands.P5 六条命令全 exit 0、failed=0**：`make test-frontend` 111 files/1350 passed、`typecheck`/`lint`/`check-docs` 各 0/0、`P5_e2e` **32 passed**、`P5_e2e_auth` **6 passed**（两条已知 flaky 本轮未触发）。**证据**：`evidence/tpv0099-bdd16-desktop_1280x800.png`（445918B，md5 `9fe1094…`，主 Agent 用 PIL 独立验证 3520×2200、灰度 stdev 36.43 → 非空白）；**注意 Playwright 每次 run 清空 `test-results/`，须引用 `evidence/` 副本**。**主 Agent 补跑全量后端套件**（P5 卡要求，后端不在 gate 内）：首轮 `2 failed/1171 passed` → 逐条定性为**预存**（① `test_admin_backup` 隔离+全量重跑双绿 = flaky，TPV0095 已登记 ② `test_cli_remote` 在 HEAD 基线 worktree 复现 = 预存环境性）→ 重跑 `1 failed/1172 passed` 与 P2 期基线逐字一致；已登记 `known-failures.md` 4 条。**残留**：完整分页扫描 22/22 条 → `e2e-` 残留 **0**（verifier 原用 `limit=200` 实为 `per_page` 默认 20、只见前 20 条，主 Agent 补全） |
| 2026-09-28 | P4 完成 TPV0099 | 代码实现通过（`P4-implementation.md` + 6 文件改动；`check-gate P4` exit 0，`P4-review.md` approved）。**实现**（逐字对照 P2 §1.1「最终规格」表）：`useZenMode(locked: () => boolean = () => false)` thunk 入参 + `zenMode`/`zenAriaText` 均 **computed**（不落 ref）+ **移除 `updateZenAria`** + 锁死短路为整函数 `return`（不 `preventDefault`/不 `stopPropagation`）+ 调用点 `() => route.meta?.zen === 'locked'`（thunk + `?.` 齐备）+ 路由 `/:slug/f` + `meta:{zen:'locked'}` + 三处文档同步。**三个禁止变体全避开**（评审独立验证变体③的 M9 拦截力：正确 `[false,true,false]` / 快照变体 `[false,false,false]`）。**评审闭环**：首轮 `needs-revision`（阻塞 1 项 = **BDD-10 清理钩子登记"请求 slug"而非"后端返回 slug"**——后端 `_retry_with_slug_suffix` 冲突时静默改 `-2` 后缀 → ①真实残留（debug DB 实测 2 条）②`afterEach`「无残留」断言锚错对象而**假绿**③可能误删兄弟 fixture）→ test-designer 修正（登记 `created.slug`，变量重绑使下游天然一致）→ 复审 **approved（阻塞 0）**。**验证**：auth spec **6 passed**、匿名 spec **32 passed**（×2 project）、`make test-frontend` **111 files / 1350 passed**（+7 = M9 新增，零回归）、残留扫描 **0**。**方法论**：本任务累计 **7 次「验证声明需要被验证」**——其中 P4 期两次由评审自己发现并纠正（DG-2 复核时踩了被验证对象的同一个 cookie 坑；新增的"活体校验"守卫实为**恒 200 的 tautology**，读的就是它登记的变量 → 检出反依赖竞态时序）。**主 Agent 已清理 2 条残留**（走 debug backend HTTP API，未用 sqlite3 直改 DB） |
| 2026-09-28 | P3 完成 TPV0099 | TDD 测试设计通过（`P3-test-cases.md` + 3 个测试文件，**26 用例**，19 条 BDD 1:1 全覆盖；`check-tdd-red.py` **exit 0 真红灯**，`check-gate P3` exit 2）。**红灯形态**：单测 6 failed/1 passed、匿名 E2E 26 failed/6 passed、auth E2E 6 failed/0 passed，**全为断言失败（B 类）无 timeout 归因**；唯一单测绿者 `test_bdd_12` 是 BDD-4/6 的**正向对照**（非锁死态行为本应不变，6 条实质断言非空断言）。**四条硬约束全实测落实**：① M9 翻转用例用 `reactive` 源（三实现并排实测判别力：正确 `[false,true,false]` PASS / 快照变体 FAIL / 现状 FAIL → 仅正确实现通过）② 断言不依赖已移除的 `updateZenAria`，且**自主规避一个 P5 误红陷阱**（`@ts-expect-error` 在 `include: src/**/*.ts` 下会因 P4 实现新签名而变 TS2578 打红 typecheck → 改用新旧签名均可编译的包装）③ E2E 区分力（BDD-3 三态独立复现 P1 的 **0/3/1** 闭环；BDD-10 三态强制互异）④ BDD-1/2/3 钉定非归档 seed `dsh-architecture`（三处写明）。**副产品**：登记 `DEBT0014`——agate 内置 vitest formatter 用**环境变量**传全量输出（1.5MB）超 `MAX_ARG_STRLEN`（11.5×）→ exit 126 → `check-tdd-red.py` 误判 A 类假红灯；**主 Agent 独立复现并定性为当前活跃的预存协议层缺陷**（剔除恶本任务 spec 的基线输出同样触发），**影响另 4 个任务 + CI backstop 会误判 P3 FAIL**；本项目以任务级 formatter（官方扩展点，判定语义等价）规避 |
| 2026-09-29 | 发布 TPV0099 | **已发布**：`git push`（origin/main = `dfa76d74`、tag `v0.25.0` = `c23efabd`）+ `make publish`（**PyPI peekview 0.25.0**，PyPI JSON API 独立复核 `info.version = 0.25.0`）。上传前独立验证 wheel 内容 6 项全过（含 `updateZenAria` 已移除、既有 zen 文案保留）。待人工：生产升级 `pipx upgrade peekview && sudo systemctl restart peekview` |
| 2026-09-29 | P8+收尾 完成 TPV0099 | 发布完成：**0.24.1 → 0.25.0**（commit `c23efabd` + tag `v0.25.0`）。`bump_type: minor` / `debt_check: reviewed`；`VERSIONS.json` + `frontend-v3/package.json` + `backend/pyproject.toml` 三处同步 0.25.0；CHANGELOG 将 `[Unreleased]` 整体归入 `[0.25.0]`（本任务 1 条 + **TPV0096 累积 5 条**，后者经 ancestry 确认未随 v0.24.1 发版），**已复验段下有实质内容、未重演 0.21.0 空段事故**。**P8 不可委托项主 Agent 亲自执行**：audit7 = `reuse_blocked`（因 `tech-debt.md` 改动在 `EXCLUDE_PRODUCE_PREFIX` 之外）→ **完整重跑 `gate_commands.P5` 6/6 全绿**（bump 前后各一次）；version 文件三处核对；`git log v0.24.1..HEAD` 对照 CHANGELOG 无遗漏。`check-gate P8` exit 2（0 WARNING）。**安全处置（高危）**：发现 `bump-version` 的 Step 4 是 `git add -A`，会 stage 158 个 `.agate-tmp/` 路径（含 **10 个明文 token/cookie**）→ 已在 `.gitignore` 新增 `.agate-tmp/` 规则并复验（staged 162→5、无凭证）；`git log --all` 确认从未入库、无历史泄漏。**READY 收尾**：debug :8888 已停、`.agate-tmp` 已删（5.8MB）、CDP :18800 属外部服务保留、README badge = tag 一致、`[PROD_NOT_TOUCHED]` |
| 2026-09-28 | P2 完成 TPV0099 | 方案设计层通过（`P2-design.md` 735 行 + 双评审 + 组长汇总 `approved`，`check-gate P2` exit 2）。**方案**：3 候选选 A = `route.meta` 派生 **computed** + node 级键盘短路（锁死时整函数 `return`，不 `preventDefault`/不 `stopPropagation`）+ **复用 zen 类**；R1 JSON-accept 404 **不处理**（系 `FRONTEND_ROUTES` 白名单的普遍行为，让 `/f` 返回 HTML 属不一致扩大）/ R2 computed（实测淘汰"setup 期 ref"，组件复用下会残留 zen 且 f 键永久失效）/ R3 整函数 return（实测澄清 P1 §2.1 归因误述：真正吞掉元素级 Escape 的是 **capture + stopPropagation**，非 preventDefault）。**13 条最小验证 V1-V13 全实跑**含三处反证。**评审闭合**：design-review G-1/G-2 + eng-review BLOCKER-1/2 → rev1 定点修订（形态唯一化 + 三个禁止变体；BDD-10 认证配对改正）+ rev2 归属补丁 → 双复审 `approved`（阻塞 0）。**关键机制发现**：`make debug-test` 裸调用**只跑 1 个 spec**（`run-e2e-tests.sh:78` 缺省 `debug-server.spec.ts`）→ `P5_e2e` 必须 `E2E_SPEC=` 定向，否则 19 条 BDD 的 E2E 层**整体零覆盖**（最坏一类假绿）；**第三种不报错假绿读法**（签名改 `locked: boolean` + 可选链可同时通过 typecheck 与 test-frontend，但把锁定态固化为 setup 期快照）已被 §1.1 显式禁止、由 M9 单测承担唯一可执行拦截。**副产品**：登记 `DEBT0013`（archived/expired banner 不在 zen 隐藏集）+ 更正 `DEBT0012`（偶发 422 → **确定性**；补记 `tail -10` 截断掩盖 FAIL 行、带 `team_id` 的 entry 匿名不可达）+ 定性 `viewer.spec.ts` 18 failed 为 TPV0095 seed 语义回归（**非 DEBT0012**，归 TPV0097/0098） |
| 2026-09-16 | 立项 TPV0099 | fullscreen-link（🟠）：全屏模式链接 `/{slug}/f`——分享场景接收者直入锁定的纯内容视图。三决策 P0 锁定：path 后缀（否决 `?f`：raw 先例/内部导航保态/免疫剪参数）、完全锁死（f/Escape 无效）、元信息条隐藏（zen 外观统一）。复用 zen 模式实现，后端零改动。roadmap #56；用户可见功能，P8 预期 bump |
| 2026-09-14 | 范围修订 TPV0097 + 立项 TPV0098 | 债务盘点实测后（用户决策"明确是问题的入 roadmap、可合并的合并立项"）重划 E2E 基建：**TPV0097 v2** 收拢「统一入口注册表（local/GHA 共用，输出用例数+耗时）+ CI E2E job + 用例可信治理」，原「分片并行」析出为 **TPV0098**（本机分片 + 硬等待剩余治理）。依据本轮实测定量：debug-server.spec 18 failed/34 passed（登记仅 3 例）、router.ts 无 /entries 路由（DEBT0011 spec 必 404）、seed 24 条 vs DB 20 条 + team_members 1 行 + 3×422。DEBT0007/0011/0012 一并转入 0097 子目标（status→in_progress + task_id），roadmap 新增 #50-55；另修复 tech-debt.md 三处 schema 违规（DEBT0009/0010 非法 category=process、DEBT0010 closed 缺 task_id） |
| 2026-09-08 | 完成 TPV0096 | e2e-fixture-selfcontained（🟡）：3 渲染类 E2E spec（mermaid/mermaid-check/mermaid-visual）自建 entry 化——e2e- 前缀确定性 slug + 防御性预删 + afterEach 清理队列 + 防生产护栏，干净 debug 环境 14 用例双 project 全绿可重复（DEBT0010 closed）；死选择器/goto 死路由/mermaid-visual 假绿一并修复；E2E 编写规范 4 条落盘 debug-workflow.md；新登记 DEBT0011（t022/verify-mermaid 同型缺陷延后）/DEBT0012（seed 422 预存）；bump_type none（纯测试改动，CHANGELOG [Unreleased]）；完整 agate P0-P8 + P6.5 judge 13/13；P8 审计 7 reuse_blocked → P5 五键全量重跑 5/5 绿；P2/P6 评审循环含 needs-revision 修复轮；复盘 retrospective.md 沉淀 6 项机制发现（平台执行模型/gate 口径/provenance 误伤等）|
| 2026-08-15 | 完成 TPV0092 | mcp-get-entry-fetch → v0.20.0 + mcp-v0.11.0（get_entry 接受任意 PeekView URL（页面/raw/分享/裸 slug）→ 跨 host 匿名读取 → 净化后结构化 JSON；publish_files 加 raw_url；后端 raw 补 ?share=/?purify=；SSRF 防护=协议白名单+响应结构校验+20MB 上限+超时；26/26 BDD PASS（:8889 跨 host 实测）；基础设施：make debug-extra 多实例 target + dev-server.sh PORT 参数化 + .gitignore lib/ 误伤修复；DEBT0004/0005 登记）|
| 2026-08-15 | 完成 TPV0094 | treeview-default-expand → v0.19.0（TreeView 默认全展开：节点 ≤2000 全展开 / 超阈值折叠+提示 banner；红线实测 5 量级确定阈值 2000——297ms 达标/5000 超预算；8/8 BDD PASS + E2E 98/98 + 单测 1232 + 后端 1078 全绿；P5→P4 retry1 修复 3 处 E2E spec locator；完整 agate P0-P8，P7 记录 1 条非核心 DEVIATION（perf 脚本位置））|
| 2026-08-13 | 完成 TPV0090 | cli-remote-xdist-fix → v0.18.6（test_cli_remote.py xdist 并发修复：worker 动态端口 18888+worker_index 消除 16 worker 端口竞争 + poll 死亡检测 + teardown 强化；4/4 BDD PASS（-n auto 连续 5 次全绿 + 全量 1078 passed 0 failed——known-failures 预存失败债还清）；完整 agate P0-P8）|
| 2026-08-13 | 完成 TPV0091 | unicode-download-header-fix → v0.18.5（中文/日文文件名下载与图片预览 500 修复：Content-Disposition 改 RFC 5987 filename*=UTF-8'' + ASCII fallback，ASCII header 字节级不变零回归；图片预览改走 /content 端点语义为读取；8/8 BDD PASS（后端 1071+1 预存 + E2E 12/12 + vision 全零 blocker）；完整 agate P0-P8）|
| 2026-08-12 | 立项 TPV0094 | treeview-default-expand（🟡）：TreeView 默认全展开 + 节点数阈值降级（红线实测确定）。纯前端单文件（TreeView.vue），零依赖零冲突，可与 TPV0090 并行。risk=low |
| 2026-08-12 | 立项 TPV0093 | star-lifecycle（🟢 长期）：基于 docs/specs/peekview-star-function-20260812.md（V2.0）。星标豁免删除 + 热度计数 + 墓碑 + 作者后台豁免提示。四决策点定稿：A archived 星标用户可读非星标不可见 / B 独立 EntryTombstone 表 / C Explore 加 [Starred] tab + 独立管理页 / D 存量起倒计时从上线条日起算。risk=high |
| 2026-08-12 | 立项 TPV0092 | mcp-get-entry-fetch（仅立项不实施）：消除 agent 读 PeekView 链接的摩擦——get_entry 接受任意 PeekView URL（页面/raw/分享链接/slug）跨 host 读取 + 净化后结构化 JSON；后端 raw 补 ?share=（私有分享一次读）与 ?purify=（base64 剥离）；SSRF 防护=协议白名单+响应结构校验；publish_files 加 raw_url。设计经多轮讨论定稿 |
| 2026-08-12 | 立项 TPV0091 | unicode-download-header-fix：TPV0089 验收补验发现（用户质疑截图盲区 → Playwright CDP 实跑暴露）——点击文件树里的中文图片.png/概要図.png 显示"图片加载失败"（500），café.png 正常。根因：后端 download_file 的 Content-Disposition header 直接放中文文件名（HTTP header 须 latin-1 编码 → UnicodeEncodeError），前端 getFileAsBase64/downloadFile 走该端点。非 TPV0089 引入，但修复内联路径后暴露。risk=medium |
| 2026-08-12 | 立项 TPV0090 | cli-remote-xdist-fix：known-failures.md 两次登记的同源预存失败（TPV0089/TPV0088）——test_cli_remote.py 在 make test-quick（-n auto 16 workers）下 4~7 failed + 3 errors（模块级 fixture 起的 :18888 server 未在 15s 就绪窗口内启动），单跑 17/17 全绿、CI 串行不受影响。用户确认立项（hotfix 条件"现成覆盖"不成立 + 方案选型有分歧 + 机制交叉）。方案候选：A 等待加长 / B 检测子进程死亡 / C 串行分组 |
| 2026-08-12 | 完成 TPV0088 | e2e-test-infra-hardening → v0.18.4（viewer.spec.ts 19 用例修复：路由 hash→history + slug 重映射 + 12 死选择器替换；e2e-safety-check.sh 加 Check 6 static mtime 校验。9 BDD 全 PASS（E2E 38/38 + mtime 三态）；P5 首轮 E2E 18 failed → 回 P4 重试修复 7 项；完整 agate P0-P8）|
| 2026-08-12 | 完成 TPV0089 | unicode-filename-link-fix → v0.18.3（path-map.ts resolvePath 加 raw 优先 + decode-once 兜底；非 ASCII 文件名图片/链接解析修复。13 BDD 全 PASS（单元 51/51 + E2E 12/12 + vision blocker 0）；P5 发现 BDD-11 断言绑定 SPA URL 实现细节 → BASELINE_CHANGE 改为内容区显示断言；P3 后 P7 从裁剪改保留（改动面扩展超 5 文件）；完整 agate P0-P8）|
| 2026-08-09 | 完成 T091 | mobile-detail-visual-polish → v0.18.2（meta-tags-bar padding16/16+换行不横滚/markdown-body移动端16px padding/底部栏padding对称性bug修复/Copy改icon-btn+Wrap改toggle-btn图标化；13 BDD 全PASS。过程含1次真实P6→P5→P4回退：P6视觉验收发现EntryMetaTagsBar.vue的flex-wrap与layout.css:466-478遗留全局规则冲突，content-area可滚动时meta-tags-bar坍缩到33px标签丢失——P5的50/50全绿因E2E测试BDD-1/2未加firstFileId落在默认svg文件从未触发；用agate-retreat-to.sh规范回退+定向修复(仅1行CSS)+重新走完整P5→P6独立验证，13/13 PASS）|
| 2026-08-07 | 立项 T089 | unicode-filename-link-fix：用户报告非 ASCII 文件名（中文等）本地图片/附件在 markdown 中链接解析失败，英文文件名正常。只读 Explore agent 已定位根因：`frontend-v3/src/utils/path-map.ts` 的 `resolvePath`/`normalizeRef` 未 decode markdown-it 已 percent-encode 的 href/src，与 pathMap 未编码的 Unicode key 不匹配。改动面单文件，零现成测试覆盖（不满足 hotfix 裁剪条件），用户选择新建独立小型 task，risk_level=low-medium |
| 2026-08-07 | 完成 T086 | admin-settings-consolidation → v0.18.0（AdminView 内容迁移为 SettingsView 第4个 tab「用户管理」+ UserMenu 管理员可发现入口 + /admin 路由删除一律404；17 BDD 全 PASS。过程含 2 次真实 P5 回退：①路由拦截 bug（P2 设计假设错误，/:slug 排在 catch-all 前拦截 /admin）②测试选择器 scope 缺陷（P5→P3 跨阶段 PAUSED，人工批准）；副产物：发现并推动修复了 agate 框架 pre-commit hook 的 exit-code 语义 bug）|
| 2026-08-07 | 立项 T088 | e2e-test-infra-hardening：源自 T087 复盘（3.1/3.2 节）。子任务 A 修复 `viewer.spec.ts`（路由 `/#/entry/{slug}` 过时 + `lu4prg`/`ngajri` slug 失效，选择器已核实未过时）；子任务 B 在 `make debug-test` 前置检查加 static mtime 校验（防前端改动未 build-frontend 导致验收假通过）|
| 2026-08-02 | 完成 T085 | render-regression-fix → v0.14.1（SVG调度/源码滚动/Markdown边距/滚动抖动/per-page下拉框 5项修复；11 BDD 全 PASS）|
| 2026-08-01 | 立项 T085 | render-regression-fix：SVG→TreeView / 源码视图不滚动 / Markdown 边距丢失 / 滚动抖动（T084 回归 + T075 调度链缺陷）|
| 2026-08-01 | 完成 T075 | structured-data-viewer → v0.14.0（TableView CSV/TSV + TreeView JSON/YAML/XML + 源码/渲染切换 + .tsv 映射修正；53 BDD 全 PASS + 1008 backend + 1177 frontend + E2E 84/84）|
| 2026-07-31 | 完成 T079 | interaction-consistency → v0.13.0（AuthButton + UserMenu 共享组件 + 移除 Explore + tag 改 BaseTag；17 BDD 全 PASS + 1125 passed 零回归）|
| 2026-07-31 | 完成 T083 | cjk-search-fix → v0.12.3（json_each 精确匹配 + jieba 预分词 + 连字符→空格 + trigger 降级 + backfill 版本标记；17 BDD 全 PASS + 1001 passed 零回归）|
| 2026-07-30 | 立项 T082 | arch-refactor：后端 DI 统一+错误格式统一+重复代码提取+create_entry 事务；前端 entry store 拆分+EntryDetailView 拆分。多维度架构审计发现 6 项结构性问题 |
| 2026-07-30 | 立项 T079+T080+T081 | T079 交互一致性修复（AuthButton/UserMenu 统一 + tag 可点击 + Explore 按钮移除）；T080 admin 用户管理（后端 disable/enable/promote/demote + CLI + 前端 /admin 页面）；T081 详情页侧边栏可拖拽调整宽度；roadmap #46 删除（需求弱）/#47→T081 |
| 2026-07-30 | 完成 T076 | entry-card-interaction → v0.12.0（EntryCard/EntryListRow <a> 拆分 + BaseTag 可点击 + Explore tag 过滤 + tooltip；完整 agate P0-P8，21 BDD 验收全 PASS，vision×19 全 blocker=0） |
| 2026-08-03 | 完成 T078 | read-tracking-hardening → v0.15.0（探针修复+聚合表+by_action/by_source+来源分类+90天清理+admin stats reads+删entry保留统计；34 BDD 全 PASS，1042 passed 0 failed）|
| 2026-08-03 | P0 T078 | read-tracking-hardening P0 更新：代码审计发现 5 个探针准确性问题（window_key 不含 action / share channel 错误 / discover 无查询 / files.py channel 不走 _detect_channel / 测试名矛盾），范围前置探针修复。display_name null 已由 T074 hotfix 移除。删 entry 保留聚合统计 |
| 2026-07-28 | 立项 T078 | read-tracking-hardening：聚合表+by_action+清理+admin stats+迁移 |
| 2026-07-28 | 立项 T076+T077 | T076 entry-card-interaction（Card a拆分+Tags可点击）；T077 timeline-mvp（project_slug+timelines表+MCP推断/过滤）；roadmap 新增 #40-45 |
| 2026-07-28 | 立项 T075 | structured-data-viewer：TableView(CSV/TSV)+TreeView(JSON/YAML/XML)+源码切换+Markdown补缺口；T076 code-search 降级 roadmap |
| 2026-07-28 | 任务整理 | T071+T072 合并→T071-docker-deploy；T035/T062/T064 降级 roadmap；新建 T074-display-name-null-fix；roadmap #2 标完成/#6 降级/#29 降级/#33 决策/#34+36+37→T071/#10 非 task |
| 2026-07-26 | 完成 T073 | ruff-sqlalchemy-regression → v0.11.1（19 处修复 + E711/E712 ignore） |
| 2026-07-26 | 完成 T069 | detail-page-header-polish → v0.11.2（auth guard async wait + header/bottom bar UI polish） |
| 2026-07-25 | 完成 T070 | mcp-docker-deployability → mcp-v0.10.0 |
| 2026-07-23 | 完成 T068 | account-settings → v0.11.0 |
| 2026-07-23 | 完成 T067 | detail-page-framework → v0.10.1 |
| 2026-07-22 | 完成 T065 | login-state-bug → v0.9.5 |
| 2026-07-22 | 完成 T031 | cold-open-performance → v0.10.0 |
| 2026-07-21 | 完成 T060 | archived-visibility-auth-refresh → v0.9.4 |
| 2026-07-20 | 完成 T059 | markdown-extensions → v0.9.3 |
| 2026-07-17 | 完成 T058 | overflow-share-redesign → v0.9.0 |
| 2026-07-17 | 完成 T056 | prometheus-metrics → v0.8.0 |
| 2026-07-17 | 完成 T055 | admin-backup-export → v0.7.0 |
| 2026-07-14 | 完成 T054 | api-safety-idempotency → v0.6.3 |
