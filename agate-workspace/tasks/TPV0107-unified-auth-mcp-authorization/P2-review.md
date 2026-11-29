---
phase: P2
task_id: TPV0107
type: review
parent: P2-design.md
trace_id: TPV0107-P2-review-lead-20261129
agent: review
status: approved
created: '2026-11-29'
reviewed_md5: 0fbef1cbf7918508518cc4d1fcbfdd84
---

# P2-review — 方案设计评审汇总（TPV0107）

本文件为 P2 阶段专家组长（`review` 角色）的汇总评审结论，**只汇总、不新评**，依据 `P2-review-eng.md`（终审轮 r5）与 `P2-review-design.md`（第 2 轮复审）并核对最终版 `P2-design.md` 指纹形成单一阶段门槛结论。

## 1. 评审对象指纹与分评审核对

| 核对项 | 实测 / 记载值 | 核对结果 |
| :--- | :--- | :--- |
| `P2-design.md` 指纹 | md5 `0fbef1cbf7918508518cc4d1fcbfdd84` / 2026 行 / 227160 B | 已核对一致 |
| 工程经理分评审（`P2-review-eng.md` r5） | `agent: plan-eng-review` / `reviewed_md5: 0fbef1cbf7918508518cc4d1fcbfdd84` / 阻塞 0 / 非阻塞 0 | `status: approved` |
| 设计复审分评审（`P2-review-design.md` r2） | `agent: plan-design-review` / `reviewed_md5: 0fbef1cbf7918508518cc4d1fcbfdd84` / `blocking_count: 0` / `warning_count: 3` | `status: approved` |

核实说明：

- 两份分评审均针对同一最终版本 `P2-design.md`（md5 `0fbef1cbf7918508518cc4d1fcbfdd84`）给出 `status: approved`，且阻塞问题数均为 `0`。
- `P2-review-eng.md` 确认历史阻塞与非阻塞项（Z1–Z4、N1–N10）全部闭合，`.agate-tmp/p2-arch-r3/verify_spec_derived.py` 复跑 12/12 项检查全部通过（含 `CHECK-10` 58 端点总账对账与 `CHECK-11` `Container` 6 场景求值）。
- `P2-review-design.md` 确认首轮 4 条阻塞项（B-1 / B-2 / B-3a / B-3b）已全部实质修复，三维度复评分均为 `8/10`（布局结构 8/10、交互行为 8/10、视觉呈现 8/10），且 `## UI 设计` 节（`:1622-1891`）与 r3 版逐字节一致。

## 2. 单一门槛判定

- **门槛结论**：`status: approved`（全票通过，阻塞项 `0`，无专家组分歧）。
- **准入判定**：`P2-design.md` 具备进入 P3（TDD 红灯）与 P4（分批实现）的锁定就绪度。

## 3. 锁定技术方向摘要

### 3.1 后端认证与授权核心（工程评审锁定）

1. **`<AUTHZ-SPEC>` 单一来源与派生校验**：`USER_ACTIONS` / `ANONYMOUS_ACTIONS` 由 `action_to_scope` 派生（I-A / I-B / I-C），经 `verify_spec_derived.py`（`CHECK-1..11`）机械校验，P1 表四 48 格与 `app.openapi()` 58 条业务操作零差异。
1. **三层合取与统一决策出口**：`decide() -> Decision(allow, failed_layer, reason)` 统一实现 `allow = user_permission ∧ credential_limit ∧ resource_policy`；`layer_status` 映射 `L3 → 401`、`L2 → 403`、`L4 → deny_status[resource.kind]`（`Entry` / `Team` / `EntryReadStats` 为 404、`ApiKey` 为 403、`Container` 为 422）。
1. **D1 / D4 / 8.3 合取与 `Q1–Q16` 裁决**：
   - D1 边界：AS 独立落 `backend/peekview/oauth/` 六模块，由 `create_app()` 条件装配，`auth.py` 保持零 AS/OAuth 代码；AS 三表 `user_id` 不建外键。
   - D4 / B1 归一：4 类粗粒度 scope（`read` / `write` / `share` / `delete`）+ 4 组禁授；`ApiKey.scopes = NULL` 保留全权，`OAUTH_ACCESS_TOKEN` 缺失或空 scope 依 I2 缺省拒绝；`EntryStatus` 仅 `archived` / `expires_at`（无 `expired`）。
   - Z1 禁授阻断：`DELETE /api/v1/apikeys/{key_id}` 标记 `scope: forbidden`（不入 `scope_set`）；16 + 3 禁授端点经 `security/credential_limit.py` 导出的 `require_non_oauth_auth` 与 `require_admin` 内置 `ensure_first_party_credential` 阻断 `OAUTH_ACCESS_TOKEN` 返回 403，`auth.py` 保持零 `oauth` 字样。
   - Z4 `Container` 隔离与 admin 位置：`self_owned` 限定 `resource.team_id is None`，`public_container` 限定 `container.team_id is None`，非空未知 `team_id` slug 绝不折叠为 `None`；admin 为 L3 因子而非 L4 旁路（`Team` 与 `Container` 档位不含 `admin_domain`，接受 R11：`?share=` 对 admin + 非成员 team entry 返回 404）；`team_owner` 独立谓词用于 read/download 档；`allow_local` 首部早退保留现状不收敛。

### 3.2 `§7.1–§7.5` 范围变更与边界状态

| 小节 | 当前状态 | 核心裁决内容 |
| :--- | :--- | :--- |
| `§7.1` | 已撤回 | `allow_local` 首部早退位于 L4 之前，与 BDD-2 非冲突，P1 保持不动 |
| `§7.2` | 已采纳 | BDD-29 的 58+6 行对照表由 P4 随 `b2` 交付 `docs/architecture/authz-model.md` |
| `§7.3` | 已声明 | 与 D1 / D4 / 8.3 逐条一致，不触发 8.5 重开 |
| `§7.4` | 已采纳 | 新增 3 个 `admin/oauth/clients` 端点受 C1–C3 约束（`require_admin` 保护、不计入 58 API）；`create_entry` 自定义 slug 保留字守卫受 C4–C5 约束（派生自 `frozenset(FRONTEND_ROUTES) | {"api", "users", "health"}`） |
| `§7.5` | 已更正 | 按主 Agent 裁决取实测 404，已更正 `P1-requirements.md:158` 表四 `team × 有效 JWT(A)` 的 `write` 与 `delete` 两格（`[BASELINE_CHANGE]`）；全文无待裁决 `[SCOPE+]` |

### 3.3 批次编排（`dispatch_plan`）

- 编排声明：`mode: static-batch` / `parallel_limit: 15` / 15 批（含 r2 新增 `b12b-revocation-metrics`，单批 `output` ≤ 3）。
- 依赖与并行：主干串行链为 `b1 → b2 → b3 → {b4, b5, b6} → b7 → b8 → b10 → {b12, b13} → b14`，仅 4 个安全并行窗口（`b9`、`b11`、`b12`/`b13` 间、`b12b`）；跨批共享件（`Credential` / `Decision`）与跨批共享测试文件唯一 owner 约定已在 `P2-design.md` `§8` 登记。

### 3.4 UI / 前端设计核心（设计评审锁定）

1. **路由归属决策（B-1 / B-2）**：`FRONTEND_ROUTES = {"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"}`；`GET /oauth/authorize` 与 `/settings` 归 SPA（双 `Accept` 均返回 `200 text/html`），`GET /api/v1/oauth/consent-context` 与 `POST /api/v1/oauth/authorize/consent`（校验 `X-CSRF-Token` + `Origin`）以及 `/oauth/token`、`/oauth/revoke`、`/.well-known/*` 归 AS。
1. **授权确认页七态表与根锚点（B-3a）**：覆盖 `unauthenticated`、`invalid-client`、`scope-forbidden`、`already-granted`、`loading`、`load-failed`、`submitting`（以及 `ready` / `approved` / `denied`），使用根属性 `data-consent-state` 作为统一状态断言锚点。
1. **`ConfirmDialog` Escape 与交互细节（B-3a）**：`b13` 为 `.confirm-dialog` 增加 `@keydown.escape="cancel"` 与 `tabindex="-1"`（全仓 8 个消费点零冲突；焦点归还与焦点陷阱明示不改并登记为既有缺陷）；授权列表撤销采用悲观回滚（`revokingId` in-flight → 成功才 `filter` 移除，失败恢复 + toast + 行内文案）；桌面 tabs 文案 `"Authorized Apps"`、移动端 `<=640px` `.revoke-btn` 单点 `min-height: 44px`；对比度与组件选型（`EmptyState` / `TimeDisplay` / `ConfirmDialog`、`--c-text-secondary`、`secondary` + `--c-error`）已对齐 `DESIGN.md` 并诚实登记 `useToast` 3000 ms 与 `danger` 2.52:1 既有偏离。
1. **BDD-44 seed 链路（B-3b）**：`scripts/seed-debug.py`（`b14`）调用 `POST /api/v1/admin/oauth/clients`（`b8`）幂等预置 `client_id='mcp'`，配合 `docs/process/oauth-deployment.md` 完成授权并写入 `oauth_grants`。

## 4. 残留 WARNING 与 P3 测试缺口交接清单

以下共 **8 项** P3 交接要点（其中第 1–5 项对应 `P2-review-eng.md` §4 锁定的 `P2-design.md §6` 第 1–20 条红灯基线，第 6–8 项对应 `P2-review-design.md` 残留的 3 条非阻塞 WARNING 与 P4/P7 实现提醒）；P3 `test-designer` 须逐项落实对应红灯用例与对齐契约，不遗漏：

1. **Z1 全集禁授端点 OAuth 阻断红灯（`§6 #20`）**：使用含全 4 scope（`read write share delete`）且属 admin 用户的 `OAUTH_ACCESS_TOKEN` 调用 `POST /api/v1/apikeys`、`DELETE /api/v1/apikeys/{key_id}`、`POST /api/v1/auth/change-password`、`PATCH /api/v1/auth/me`、`DELETE /api/v1/auth/me`、`GET /api/v1/admin/stats`、`POST /api/v1/admin/oauth/clients`，全部返回 403；同时 `SESSION_JWT` 与存量 `API_KEY(scopes=NULL)` 调 `DELETE /api/v1/apikeys/{key_id}`（owner / admin）仍返回 200，非 owner 非 admin 仍返回 403。
1. **Z2 / Z4 `Container` 三层失败状态码与四分支红灯（`§6 #20`）**：`POST /api/v1/entries` 在 `allow_anonymous_create=False` 匿名调用返回 401（L3）；OAuth token 缺 `write` scope 返回 403（L2）；L4 四分支全部覆写红灯——① 已登录非成员（含普通用户及非成员 admin）传他人 `team_id != None` 返回 422，② 已登录用户传未知 `team_id="no-such-team"`（不折叠为 `None`）返回 422，③ 已登录用户建个人 entry（`team_id=None`）返回 201，④ 匿名传 `team_id != None` 返回 422。
1. **Z3 / N10 / R11 与五类资源形状红灯（`§6 #12c, #20`）**：`decide()` 覆盖全部 5 类 `resource.kind`（`Entry` / `Team` / `ApiKey` / `EntryReadStats` / `Container`）；非 owner 的 team 成员调 `GET /api/v1/teams/{slug}` 返回 200（N10）；admin 对他人 team 5 项操作仍返回 404；admin + `?share=` 访问非成员 team entry 返回 404（R11）；`decide(..., resource=None)` 调用点仅限 4 个列表/批量端点（`GET /entries` / `GET /teams` / `GET /stars` / `DELETE /stars`）。
1. **X1–X4 单一来源、归一矩阵、分档与适应度红灯（`§6 #1–#12d, #19`）**：覆盖 `scopes` 9 种输入归一（B1，`§6 #10`）、`user_permission` 9 行实测 + 7 个 P1 场景（`§6 #11`）、L4 同谓词不同 action 五条红灯含 `team_owner` 与 `POST /shares` on team entry（`§6 #12b`）、`decide()` / `classify()` / `USER_ACTIONS` / `ACTION_TO_SCOPE` 唯一定义与 `auth.py` 零 AS / `resource_policy.py` 零 `is_admin` / `security/` 零 `expired` 机械检查（`§6 #1–3, #12, #12d`），以及 `verify_spec_derived.py` 12 项 CHECK（含 `CHECK-10` 58 端点总账与 `CHECK-11` `Container` 四场景，`§6 #19`）。
1. **路由归属、`§7.4` C1–C5 与前端七态 / Escape / Seed 红灯（`§6 #5, #8, #13–#18`）**：覆盖 `.well-known/*` 双 `server.api_key` 配置 × 三种 `Accept`（`§6 #5`）及路由注册顺序索引小于 `serve_spa_catchall`（`§6 #13`）；`/settings` 与 `/oauth/authorize` 双 `Accept` 返回 `200 text/html`（`§6 #14`）；3 个 `admin/oauth/clients` 端点非 admin 返回 403 且幂等 201/200、不计入 58 业务 API（`§6 #17`）；`create_entry` 自定义 slug 保留字守卫含 monkeypatch `FRONTEND_ROUTES` 派生验证与随机 slug 放行（`§6 #18`）；授权确认页 `data-consent-state` 七态与桌面/移动双视口（`.desktop-only` / `.mobile-only`）E2E、`ConfirmDialog` Escape 单测以及 `make debug-seed` 预置 `client_id='mcp'` 闭环（`§6 #8, #15, #16`）。
1. **`P2-review-design.md` 残留 WARNING（W-2 / W-9）与 r1 旧文绕行提示**：`P2-design.md:1654` 仍写 `--content-max`（权威值为 `:1747` `max-width: 800px`），`:1657` 引 `DESIGN.md:263` 实为 `:271`，`:118` 与 `:450` 仍残留 r1「`/oauth/authorize` 返 JSON / 响应头注入」旧文。**P3 编写路由与 E2E 用例时必须以 `## UI 设计` `:1578-1605` 权威口径为准**（`/oauth/authorize` 归 SPA 返 `text/html`，`/api/v1/oauth/consent-context` 归 AS 返 JSON），并交由 P4 / P7 清理文档一致性。
1. **`P2-review-design.md` 残留 WARNING（W-8）`api/oauth.ts` 形状契约对齐**：`listGrants()` 返回项按 `§4.3:1317` 约定包含 `grant_id`、`client_id`、`client_name`、`scopes`、`created_at`（ISO UTC 字符串）；`OAuthConsentView.vue` 将 `route.query` 的 OAuth 参数（`client_id` / `redirect_uri` / `scope` / `state` / `code_challenge` / `code_challenge_method` / `response_type`）原样透传 `getConsentContext()`。**P3 前端单测与 E2E mock / 断言须显式覆盖该数据契约，P4 在 `b12` / `b13` 落地**。
1. **`P2-review-design.md` 非阻塞提醒——`allow_public_clients` 与 `seed-debug.py` 协同（`b8` / `b14`）**：`§2 Q10`（`:484`）约定 `allow_public_clients` 默认 `false`，而 `B-3b`（`:1614`）由 `seed-debug.py` 预置 `client_id='mcp'`（PKCE public client）。**P3 涉 BDD-44 与 `make debug-seed` 链路测试需显式验证 admin 预置 PKCE public client 与 `PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS` 配置的预期行为，P4 在 `b8` / `b14` 与 `docs/process/oauth-deployment.md` 中予以明确**。
