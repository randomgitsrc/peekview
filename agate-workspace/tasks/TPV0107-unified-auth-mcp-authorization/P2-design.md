---
phase: P2
task_id: TPV0107
type: design
parent: P1-requirements.md
trace_id: TPV0107-P2-20261129
status: draft
created: '2026-11-29'
agent: architect
candidate_count: 3
packages:
- peekview
- mcp_server
- frontend-v3
- docs
domains:
- backend
- frontend
- mcp
- security
ui_affected: true
ui_design_section: true
ui_design:
  shape: layout
  dimensions:
    布局:
      status: covered
    交互:
      status: covered
    视觉:
      status: covered
dispatch_plan:
  mode: static-batch
  parallel_limit: 15
  batches:
  - id: b1-credential-typing
    complexity: medium
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_credential.py
      tests/test_t082_dedup.py -q
    output:
    - backend/peekview/security/credential.py
    - backend/peekview/auth.py
    - backend/peekview/api/_shared.py
  - id: b2-grant-protocol-l2
    complexity: medium
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_grant_protocol.py
      -q
    output:
    - backend/peekview/security/grant_model.py
    - backend/peekview/security/credential_limit.py
    - docs/architecture/authz-model.md
  - id: b3-access-decision-core
    complexity: high
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_access_decision.py
      tests/test_tpv0107_fitness.py -q
    output:
    - backend/peekview/security/user_permission.py
    - backend/peekview/security/resource_policy.py
    - backend/peekview/security/access_decision.py
  - id: b4-converge-entry
    complexity: high
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_entry_lifecycle.py
      tests/test_share_team.py tests/test_team_visibility.py -q
    output:
    - backend/peekview/services/entry_service.py
    - backend/peekview/api/entries.py
  - id: b5-converge-files-share
    complexity: high
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_file_service.py
      tests/test_entry_file_order.py tests/test_raw_api.py tests/test_share_access.py
      tests/test_share_security.py -q
    output:
    - backend/peekview/api/files.py
    - backend/peekview/services/share_service.py
  - id: b6-converge-team-apikey
    complexity: medium
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_team_visibility.py
      tests/test_apikey.py tests/test_admin_perm.py -q
    output:
    - backend/peekview/services/team_service.py
    - backend/peekview/services/apikey_service.py
    - backend/peekview/api/apikeys.py
  - id: b7-oauth-core
    complexity: high
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_oauth_as.py
      -q
    output:
    - backend/peekview/oauth/starlette_adapter.py
    - backend/peekview/oauth/grants.py
    - backend/peekview/oauth/store.py
  - id: b8-oauth-surface
    complexity: high
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_oauth_lifecycle.py
      tests/test_tpv0107_csrf.py tests/test_tpv0107_wellknown.py -q
    output:
    - backend/peekview/oauth/server.py
    - backend/peekview/oauth/wellknown.py
    - backend/peekview/oauth/csrf.py
  - id: b9-schema-config
    complexity: medium
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_migration.py
      -q
    output:
    - backend/peekview/models.py
    - backend/peekview/database.py
    - backend/peekview/config.py
  - id: b10-main-wiring
    complexity: medium
    tests_filter: cd backend && .venv/bin/python -m pytest tests/test_tpv0107_wellknown.py
      tests/test_content_negotiation.py -q
    output:
    - backend/peekview/main.py
    - backend/peekview/api/auth.py
  - id: b11-mcp
    complexity: medium
    tests_filter: cd packages/mcp-server && npm run test:unit
    output:
    - packages/mcp-server/src/credential.ts
    - packages/mcp-server/src/server.ts
    - packages/mcp-server/src/client.ts
  - id: b12-frontend-consent
    complexity: high
    tests_filter: E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test
    output:
    - frontend-v3/src/router.ts
    - frontend-v3/src/views/OAuthConsentView.vue
    - frontend-v3/src/api/oauth.ts
  - id: b12b-revocation-metrics
    complexity: low
    output:
    - scripts/measure-revocation-latency.py
  - id: b13-frontend-settings
    complexity: high
    tests_filter: E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test
    output:
    - frontend-v3/src/views/SettingsView.vue
    - frontend-v3/src/components/settings/AuthorizedAppsTab.vue
    - frontend-v3/src/components/ConfirmDialog.vue
  - id: b14-e2e-docs
    complexity: medium
    tests_filter: E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test
    output:
    - frontend-v3/e2e/tpv0107-auth-oauth.spec.ts
    - docs/process/oauth-deployment.md
    - scripts/seed-debug.py
prod_touched: false
---

# P2-design — TPV0107 Peekview 统一访问认证与 MCP 授权体系建设

> 输入：`P1-requirements.md`（1014 行 / 45 BDD / §4 同类扫描 / §5 D4 原料 / §7 Q1–Q16）、`P0-brief.md`（8.1 D1 / 8.2 D4 / 8.3 合取 / 8.5 不重开）、`P1-review.md`（10 条 WARNING）。
> 已定决策 **D1 / D4 / 8.3 全文遵守，未推翻**。Q15（`allow_local` 旁路）按主 Agent 边界**不纳入范围**，仅登记。
> `[PROD_NOT_TOUCHED]` 本轮全部实测在 `.agate-tmp/p2-arch/` 隔离实例内完成，未触碰 `:8080` / `~/.peekview/` / pipx。

---

## 0. 本文件如何回答 P1

| P1 交付 | 本文件落点 |
|---|---|
| 45 条 BDD | §1 影响面梳理逐条挂 BDD 编号；§2 每个裁决给出**可判定的落点** |
| §7 Q1–Q16（16 个必答问题） | **§2 逐条给出裁决结论，16/16 全部有答案** |
| §5 的 58 API × 6 MCP 工具原料 | §2 的 Q13 完成**全表推导**（58 行逐条归组 + 6 工具映射），Scope 类别数由此推出 |
| §9 `requires_minimal_validation: true` | 正文 `minimal_validation` 块：MV-A~MV-G + MV-4/MV-5 共九组实测（不是推演），`result: confirmed` |
| C7（技术选型有比较与依据） | §1.4 三候选方案 + 实测证据 |
| C31（配置/迁移/升级/回滚文档） | §2 的 Q11（迁移与回滚）+ §7.3 边界声明 + §6 完成标志 + P8 交付清单 |

---

## 1. 影响面梳理（强制三节，先于候选方案）

> 依据：P0 卡片量级预判 → P1 §4 同类扫描清单 → **P2 候选方案级细化**。以下每条都有本轮 grep / 实跑证据（证据行后缀 `〔实测〕` 的条目为本轮亲自跑出，非引用 P1）。

### 1.1 改什么（Modify）——逐文件逐函数 + 关联 BDD

#### M1 新增：统一凭证判别单点（BDD-10、BDD-33、BDD-35）

| 落点 | 改动 | 关联 BDD |
|---|---|---|
| **新建** `backend/peekview/security/credential.py` | `classify(request) -> Credential \| None`（唯一判别入口）；`Credential` = `kind` + `material` + `user_id` + `api_key_id` + `grant_id` + `scopes`；`classify_authorization_header(value)` / `classify_cookie(request)` / `classify_query(request)` 三个子入口 | BDD-10 |
| `backend/peekview/auth.py:138-189, 203-217` `get_current_user` / `require_admin` | `get_current_user` 改为 `principal = classify(request)` + `resolve_user(principal)`（**保持返回类型 `User \| None` 与 4 级优先级不变**）；`require_admin` 内置调用 `ensure_first_party_credential(request)`（定义在 `security/credential_limit.py`），遇 `OAUTH_ACCESS_TOKEN` 抛 `ForbiddenError`（403）——**`auth.py` 内不出现 `oauth`/`grant`/`authorization_server` 字样**（守住 BDD-26 与 §6 #3） | BDD-7、BDD-10、BDD-13、BDD-26 |
| `backend/peekview/auth.py:112-134` `create/decode_access_token` | payload 增 `typ: "session"` + `aud: "peekview-api"`；`decode_access_token` 增 `audience=` 参数；**无 `typ` 的旧 payload 缺省视为 `session`**（旧 token 零迁移） | BDD-38、BDD-23 |
| `backend/peekview/auth.py:158-161` cookie 分支 | 从"任意值直接当 JWT"改为"先 `classify_cookie`，非会话类 → 忽略" | BDD-10 |
| `backend/peekview/api/_shared.py:85-87` `_looks_like_jwt` | **删除**，判别迁入 `credential.py`（`test_t082_dedup.py:35-39` 的"全局唯一"断言随之迁移到新函数） | BDD-33 |
| `backend/peekview/api/_shared.py:90-118` `_is_global_api_key_auth` | 语义保留，内部改为 `classify(...).kind is MASTER_KEY`；**调用方签名不变**（6 处消费点不动） | BDD-12 |
| `backend/peekview/main.py:345`、`:351` | `startswith("pv_")` 硬编码字面量 → `credential.API_KEY_PREFIX` / `credential.OAUTH_TOKEN_PREFIX` **两侧同时改**（P1 W-2：只改一行会让两种载体行为分裂，BDD-38 会抓） | BDD-38 |
| `packages/mcp-server/src/server.ts:98-118` `authenticate` | 从"只认 `pv_` 前缀"改为调用与后端同源的判别规则：接受 `pv_` + `at_`；`{ ok: false, status: 401 }` 语义不变 | BDD-33 |

#### M2 新增：L2/L3/L4 统一判定（BDD-3、BDD-30/31/32、BDD-39）

| 落点 | 改动 | 关联 BDD |
|---|---|---|
| **新建** `backend/peekview/security/user_permission.py` | `user_permission(credential, action) -> Authority`（L3：**账户层能力门槛**，输出 `Authority(ok, scope, user_id)`；**唯一读 `is_admin` 的位置**，且 `is_admin` 只决定授权域 `scope ∈ {ALL, SELF}`、不决定 `ok`。**完整形式化见 §2 Q16——本文件是全文唯一的 L3 定义处，不在此重复**） | BDD-3、BDD-32 |
| **新建** `backend/peekview/security/credential_limit.py` | `credential_limit(credential, action) -> bool`（L2：`scope=="forbidden"` 遇 `OAUTH_ACCESS_TOKEN` 恒 False / 其余非限权凭证放行；一般动作 `required_scope(action) ⊆ normalize_scopes(credential)`；**归一表见 §2 Q4**）；并导出 `require_non_oauth_auth`（FastAPI 依赖）与 `ensure_first_party_credential`（拒绝 `OAUTH_ACCESS_TOKEN` → 403）作为 16+3 个「不可授予·禁止」端点的统一阻断出口 | BDD-29、BDD-31 |
| **新建** `backend/peekview/security/resource_policy.py` | `resource_policy(credential, authority, endpoint, resource) -> bool`（L4：**按 `resource.kind` × `action` 查 `<AUTHZ-SPEC>` 的 `kind_tier` / `status_tier`**；**L4 内不出现 `is_admin`**，只消费 L3 给出的 `authority.scope`；**必须按 action 分档**——`is_public` / `team_member` / `team_owner` 只在 read/download 档成立，write/delete/share 档只有 owner 与 admin 授权域；**`resource is None` 时返回 True**（无输入）。完整规格与三张档位表见 §2.16.1 / §2.16.3，**本行不复制**） | BDD-32、BDD-8 |
| **新建** `backend/peekview/security/access_decision.py` | **唯一 L4 入口** `decide(credential, endpoint, resource) -> Decision(allow, failed_layer, reason)`；`allow = Authority.ok ∧ credential_limit ∧ resource_policy`（8.3 合取，I1–I3）。**契约两种形态都实现**：`resource is None`（列表/批量）与具体资源（详情/下载/share/delete）；失败时按 `failed_layer` 映射状态码（`L3→401`、`L2→403`、`L4→deny_status[resource.kind]`，见 §2.16.5） | BDD-30/31/32 |
| `backend/peekview/services/entry_service.py:97` | `can_read_entry` 首行 `if entry.is_public or is_admin: return True` → 改为 `return decide(credential, "read", entry).allow`；**函数签名保留**（1 消费点 `:441` + 测试不改） | BDD-32 |
| `backend/peekview/services/entry_service.py:806/808/813` | 三连判 → `decide(..., "write" \| "delete", entry)` | BDD-3、BDD-39 |
| `backend/peekview/services/entry_service.py:1010/1015/1017` | delete 路径三连判 → `decide(..., "delete", entry)`（**Q15：`allow_local` 早退分支在 `:993` 保留原样，不删不弱化**） | BDD-3、BDD-39 |
| `backend/peekview/services/entry_service.py:424` | `if not is_admin and current_user_id is None` → `decide` | BDD-3 |
| `backend/peekview/services/share_service.py:51/129/169` | `if not is_admin and entry.owner_id != current_user_id` → `decide(..., "share", entry)` | BDD-3、BDD-5 |
| `backend/peekview/services/team_service.py:86`（`get_team`）/ `:217-219`（`_assert_owner`） | 复合判 → `decide(..., endpoint, team)`；**r3 明确：`Team` 档位表不含 `admin_domain`** ⇒ admin 对他人 team 仍是 404（与现状一致，见 §2.16.5） | BDD-3 |
| `backend/peekview/services/apikey_service.py:143` | `if not is_admin and api_key.user_id != user_id` → `decide(..., endpoint, api_key)`；**`DELETE /api/v1/apikeys/{key_id}` 为 `scope: forbidden, tier: delete, resource: ApiKey`**：`OAUTH_ACCESS_TOKEN` 在 L2 返 403，`SESSION_JWT`/存量 `API_KEY` 走 L4 `owner ∨ admin_domain`（`deny_status=403`，§2.16.5） | BDD-3 |
| `backend/peekview/api/apikeys.py:25/50/60/71` | 全部 4 个端点 `Depends(require_auth)` → `Depends(require_non_oauth_auth)`（阻断 `OAUTH_ACCESS_TOKEN` 返 403，**保留 `SESSION_JWT`/`API_KEY` 访问**） | BDD-30、Q13 |
| `backend/peekview/api/auth.py:208/234/258` | `PATCH /me`、`DELETE /me`、`POST /change-password` 改为 `Depends(require_non_oauth_auth)`（**`GET /me` 保持 `Depends(require_auth)`**，属 Q13 `account`） | BDD-30、Q13 |
| `backend/peekview/api/entries.py:47` `_share_cookie_allowed_for_user` | `entry.owner_id == current_user.id or current_user.is_admin` → `decide` | BDD-3 |
| `backend/peekview/api/entries.py:210-260`（`?share=` 分支的 normal-access 优先判断） | 内联的 `is_public or (owner / admin / team_member / team_owner)` 复合条件 → `decide` | BDD-3、BDD-8 |
| `backend/peekview/api/entries.py:392` | reads 端点所有权判 → `decide` | BDD-3 |
| `backend/peekview/api/files.py:473`（`current_user = get_current_user(request)` **直接调用**，非 Depends） | 改用 `classify` + `decide`；**这是 P1 §4.3 点名最易漏的一处** | BDD-3、BDD-8 |
| `backend/peekview/api/files.py:495-520` | 复合 L4 条件（public / admin / owner / team）→ `decide` | BDD-3、BDD-39 |

> 收敛依据（本轮 grep〔实测〕）：散写 L4 **13 行 / 5 文件**——`apikey_service.py:143`、`entry_service.py:97/424/806/808/813/1010/1017`、`team_service.py:86`、`share_service.py:51/129/169`、`api/entries.py:392`（另 `files.py:495-520` 复合块、`entries.py:47` 辅助函数）。`can_read_entry` 仅 **1 个**消费点（`entry_service.py:441`）。

#### M3 新增：AS 模块（D1 含义 1：不与 `auth.py` 同文件）

| 落点 | 改动 | 关联 BDD |
|---|---|---|
| **新建** `backend/peekview/oauth/__init__.py` / `server.py` / `grants.py` / `store.py` / `starlette_adapter.py` / `wellknown.py` / `csrf.py` | AS 全部实现；**`auth.py` 内不出现任何 AS 路由或 grant 持久化** | BDD-26 |
| **新建** `backend/peekview/oauth/starlette_adapter.py` | authlib `rfc6749` 的 Starlette 适配层（≈180 行等价物，见 §1.4 选型实测） | BDD-26、C7 |
| `backend/peekview/main.py:530-565`（`raw_shortlink` / `llms.txt` / `/metrics` / `_setup_static_files` 之间） | **`.well-known` 路由必须注册在 `_setup_static_files(app)`（`:562`）之前**〔MV-A 实测：之后注册 → 100% 被 catch-all 吞，双 Accept 皆错〕 | BDD-16/17/18/19 |
| `backend/peekview/main.py:314-386`（`api_key_auth` 中间件放行面） | 放行面加入 `.well-known/*` 前缀；**这是 BDD-16/17 在"已设 master key"配置下唯一的通过路径**〔MV-B 实测：现状三种 Accept 全 401，端点根本没被调用〕 | BDD-16/17/18 |
| `backend/peekview/main.py:435-444`（10 个 `include_router`） | 追加 `if config.oauth.enabled: app.include_router(oauth_router)`——**单点条件装配**，OAuth 关闭时零路由 | BDD-24 |
| `backend/peekview/main.py:145-192` `create_app` | 追加 `if config.oauth.enabled: _setup_oauth(app)`（装配 AS service + 中间件） | BDD-24、BDD-27 |
| `backend/peekview/config.py` | 新增 `class PeekOAuth(BaseSettings)` + `PeekConfig.oauth`（见 §2.10）；**默认 `enabled=False`** | BDD-24、BDD-25 |
| `backend/peekview/models.py` | 新增 `OAuthClient` / `OAuthGrant` / `OAuthToken` 三表；**`user_id` 为普通整数列、不建外键**（见 §5 MV-4 裁决） | BDD-28 |
| `backend/peekview/database.py` `_run_migrations` | 幂等追加三表创建 + `api_keys.scopes` 幂等 `ADD COLUMN`（`ALTER TABLE ... ADD COLUMN scopes TEXT DEFAULT NULL`） | BDD-11、BDD-28、BDD-38 |
| `backend/peekview/models.py:266-308` `ApiKey` | 新增 `scopes: str \| None = None`（逗号分隔；**列值 `NULL` = 全权 = 现行为**，`""` 空串 = 显式空 = 全拒。语义与归一表见 §2 Q4 补充） | BDD-12、BDD-38 |

#### M4 前端（BDD-40/41/42/43/44）

| 落点 | 改动 | 关联 BDD |
|---|---|---|
| `frontend-v3/src/router.ts` | 新增 `/oauth/authorize`（`OAuthConsentView`）与 `/settings?tab=authorized-apps`（非新路由，走既有 `/settings`）；**`/oauth/authorize` 必须注册在 `/:slug`（`router.ts:55`）之前** | BDD-42、BDD-43 |
| `backend/peekview/main.py:25` `FRONTEND_ROUTES` | **最终内容（r2 精确列出，回应 B-1/B-2）**：`{"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"}` —— 相对现值新增 **2 项**：`"settings"`（修既有缺陷，B-2）与 `"oauth/authorize"`（新路由，B-1）。〔本轮实测：现值 = `{'', 'explore', 'login', 'settings/apikeys'}`；加入 `settings` 后 `/settings` 双 Accept 均 200 text/html；`/oauth/authorize` 由 AS 端点接管后双 Accept 均 200 JSON〕 | BDD-43 |
| `frontend-v3/src/views/SettingsView.vue:20-95` | `validTabs` 增 `'authorized-apps'`；desktop `tab-nav` + `tab-content` 各增一项；**mobile `mobile-stacked` 区也须增 `<section>`**（双套渲染，P1 §2.6.2 / BDD-41） | BDD-40、BDD-41 |
| **新建** `frontend-v3/src/components/settings/AuthorizedAppsTab.vue` | 列表（应用标识 / 授权范围 / 授权时间）+ 撤销按钮；`data-testid` 见 §4.3 | BDD-40、BDD-41 |
| **新建** `frontend-v3/src/views/OAuthConsentView.vue` | 授权确认页（同意 / 拒绝）；`data-testid` 见 §4.3 | BDD-42、BDD-45 |
| **新建** `frontend-v3/src/api/oauth.ts` | `listGrants` / `revokeGrant` / `getConsentContext` / `submitConsent`（带 `X-CSRF-Token`） | BDD-40、BDD-45 |
| `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` | **新建** spec（既有 `frontend-v3/e2e/*.spec.ts` 实测 **45 个**，无 auth/oauth 类覆盖；P1 §1.4 记的 46 把 `evidences/` 目录也算了进去 —— 本轮 `find frontend-v3/e2e -name '*.spec.ts'` 实测 = **45**） | BDD-40/41/42/43/44 |

#### M5 MCP 下游凭证（BDD-34）

| 落点 | 改动 | 关联 BDD |
|---|---|---|
| `packages/mcp-server/src/client.ts:39`（`request()` 业务请求） | 不再转发客户端原始 token；改为持有 **MCP Server 自身**的 AS 凭证并换取 audience=`peekview-api` 的 access token | BDD-34 |
| `packages/mcp-server/src/client.ts:136`（`validateToken` → `/auth/me`） | 同上（就地换 token 后自校验） | BDD-34 |
| `packages/mcp-server/src/client.ts:222`（`fetchEntryRaw` 无凭证公网抓取） | **不改**（本就无凭证），但登记入威胁面（S4） | — |
| `packages/mcp-server/src/server.ts:190`（`auth.userToken` 进 session 上下文） | 存**换取后的下游凭证**，不存客户端原始 token | BDD-34 |

#### M6 文档与证据（C31、BDD-29、BDD-21）

| 落点 | 改动 |
|---|---|
| **新建** `docs/architecture/authz-model.md` | 四层职责 + 六元关系 + I1–I3 + **58 行 × 6 工具完整对照表**（BDD-29 判据源）+ API Key 权限边界陈述（BDD-12）+ 失效语义缺口陈述（BDD-15） |
| **新建** `docs/process/oauth-deployment.md` | 配置 / 迁移 / 升级 / 回滚四章 + **"如何产生 ≥1 条授权记录"的 seed 步骤**（BDD-44 前置） |
| **新建** `scripts/measure-revocation-latency.py` | 四类撤销延迟测量（方法 + 实测值 + 环境三字段输出，BDD-21） |

### 1.2 不改什么（Not Modify）——"看起来该改但决定不改"

| 范围 | 看起来该改的理由 | 决定不改的理由 |
|---|---|---|
| **`allow_local` 旁路**（`api/entries.py:477` `allow_local = no_server_auth and current_user is None`） | 无凭证可删任意 entry（P1 §1.2 表四 ※，MV 复现：DELETE 200 且真删） | **Q15 主 Agent 已裁决不纳入范围**。改变的是既有 local 模式部署语义，属产品/兼容判断。本任务只做两件事：① 登记为已知风险（本节）② **确保 M2 的 L4 统一化覆盖 `delete_entry` 路径**（`:1010/1015/1017` 走 `decide()`）——**这不收敛旁路**（`allow_local` 早退在 `entry_service.py:993`，位于三处 L4 检查 `:1010/1015/1017` **之前** ⇒ 匿名/无凭证请求在 `:993` 就已 `return`，**永远走不到 `decide()`**），但**不承诺**本次修掉旁路本身、**不删** `:477` 的赋值语句、**不改** `delete_entry` 的 `allow_local` 形参。P4 见到 `allow_local` 一律不改。 |
| `ApiKey` 现有 9 字段（`models.py:266-308`） | 可加 scope/用途/audience 使其与 Grant 同构 | D4 明令"本次**不强制**引入 API Key Scope"。只**新增** `scopes` 可空列（列 `NULL`=全权，见 §2 Q4 归一表），**不改**任何既有字段与 `verify_api_key` 的返回语义（Q4） |
| `EntryShare` 表结构与 `share_service` 全部消费点 | 可泛化成统一 `grants` 表 | 需 schema 迁移 + 改 5 处消费点，收益远低于风险，且 D4 禁止扩大。**改为 Grant 协议 adapter**（只读属性映射，零表变更、零行为变更），见 Q3 |
| `cli.py` 的 13 处 `is_admin` | 权限模型变更的正牌消费点 | CLI 本地直连 DB，不走 HTTP 认证链路；改造无收益。仅受 BDD-38 兼容约束 |
| `entries.owner_id` / `team_members.user_id` 的 `CASCADE` 外键 | 与 BDD-28 期望形态相反 | BDD-28 明写"**不回溯**要求改造既有表"，只约束 AS 三张新表 |
| `_is_global_api_key_auth` 的 6 个消费点签名 | 可统一到 `decide()` | 它是"实例级 master key"语义，**不是用户资源授权**，不属 L2 合取式因子（master key = 绕过用户体系）。内部实现改用 `classify`，对外签名不动 |
| `share_service.verify_share_token` / `verify_share_cookie` 的 `view_count+1` | 可移到 `decide()` | 是**用量计量**副作用，不是判定；改造会让计量与判定纠缠。`decide()` 只**读**状态 |
| 前端 `LoginDialog.vue` | BDD-42 说明 `/login` 在 `FRONTEND_ROUTES` 但前端无该路由，看起来该"补齐" | **A9 的死配置不是本次缺陷**，补齐会新增一个非需求页面。授权确认页**不照抄**"先占白名单再补页面"的顺序（BDD-43 第二判据），而是**路由与白名单同批提交** 。**但 `LoginDialog` 本身复用不改**：确认页的「未登录」态（B-3a 状态 1）调用既有 `LoginDialog` 打开登录，不新建登录页 |
| 前端 `ConfirmDialog.vue` 的**焦点归还 / 焦点陷阱** | 确认页与撤销确认都要键盘可用，看起来一并补齐 | **不在本次修**：二者是既有缺陷（`visible=false` 后无 focus 逻辑；无 trap），影响 **8 个消费点**，属独立任务。**但 Escape 处理要加**——它是原设计误写为"已存在"的断言，且撤销确认是必需交互 ⇒ Escape 落到 **b13**（见 UI 设计「可访问性事实修正」）。P4 只加 `@keydown.escape` + `tabindex="-1"`，**不得**顺手实现焦点陷阱 |
| `packages/mcp-server` 的 stdio 支持 | MCP 生态惯例 | BDD-37 显式禁止；当前 `StdioServerTransport` 零命中，引入需独立产品需求 |

### 1.3 风险在哪（Risk）——每条配缓解措施

| # | 风险 | 证据 / 量级 | 缓解措施 |
|---|---|---|---|
| **R1** | **`main.py:345` / `:351` 两行 `pv_` 字面量漏改一处** → `X-API-Key` 与 `Authorization: Bearer` 两种载体行为分裂 | P1 W-2 点名；BDD-38 恰好要求两种载体都成功 | 两行**同批同 commit** 改；P3 红灯覆盖两种载体 × 两种 master key 配置（4 格） |
| **R2** | **`.well-known` 注册点错位** → 全盘被 catch-all 吞 | 〔MV-A〕实测：注册在 `_setup_static_files` 之后 → `*/*` = text/html、`json` = 404 Entry not found；之前 → 三种 Accept 全 200 JSON | 固化断言：`backend/tests/test_tpv0107_wellknown.py` 直接断言 `app.routes` 中 `.well-known` 的 index < `serve_spa_catchall` 的 index（**结构断言，不依赖运行**） |
| **R3** | **已设 master key 时中间件 401** → BDD-16/17 在真实部署分支上必 FAIL | 〔MV-B〕实测：三种 Accept 全 401，端点未被调用 | 中间件放行面显式加 `.well-known/*`；P6 **必须在两种 master key 配置下分别验收**（P1 §1.6 W-10 要求） |
| **R4** | **Q16 裁决导致既有测试变红**：`tests/test_share_team.py:74-99` 断言"admin 可为非自己 team entry 建 share = 201" | 〔MV-3〕实测：admin 对非成员 team entry 现状 read/patch/share/delete **全 200** | **有意的行为变更**（BDD-32 直接要求）。P3/P4 须把该用例改为「admin 非成员 → 404」，并在 P7 登记 `[DEVIATION]`（涉及 BDD-32 核心设计目标，已落地故非 BLOCKER）。P4 不得为"保绿"而放宽 `decide()` |
| **R5** | **Python / Node 两端权限逻辑漂移**（P0 R5） | `server.ts:104` 只认 `pv_`；后端 6 个判别点互不知情 | 判别规则**字面级同源**：`credential.py` 的 `CREDENTIAL_PREFIXES` 常量与 `packages/mcp-server/src/credential.ts` 由同一份 `docs/architecture/authz-model.md` 表格定义；P3 加一条跨端一致性测试（Node 侧读同一份 fixture JSON） |
| **R6** | **schema 变更破坏存量** | 新增 3 表 + 1 列 | 全部幂等（`CREATE TABLE IF NOT EXISTS` / 先查 `PRAGMA table_info` 再 `ADD COLUMN`）；`ApiKey.scopes` 默认 NULL = 现行为；回滚 = `PEEKVIEW_OAUTH__ENABLED=0`（表留着无害） |
| **R7** | **Q2 有状态校验的性能代价** | 〔MV-G〕实测：现状 `/auth/me` via JWT = **1.51 ms/req**、via `pv_` = **1.53 ms/req**（两条路径**本来就每请求查库**） | 同量级 → 不做缓存层（无缓存 = 无传播问题 = 无 C22 的"缓存延迟"争议）。P5 加一组 token 校验延迟度量入 BDD-21 报告 |
| **R8** | **CSRF 反向对照做不出来**（BDD-45 要求"移除该校验后同一请求变为成功"） | 〔MV-F〕实测：现状跨源 PATCH 带受害者 Cookie → **200 成功**（零服务端校验）⇒ 反向对照在现状下退化 | 必须**新建**校验点：P3 的红灯用例写成「无 `X-CSRF-Token` → 403 / 有 → 200」，两个方向都可跑（不是"恰好也 403"） |
| **R9** | **前端新路由掉进 entry slug 解析** | 〔MV-D〕实测：未登记 → `Accept: application/json` = `404 Entry not found`；登记后 = `200 text/html` | 路由文件与 `FRONTEND_ROUTES` **同 commit**；P3 红灯覆盖**双 Accept**（BDD-43） |
| **R11** | **（r3 新增，我实测发现，非复审点名）`?share=` 通道对 admin 的行为变更**：`api/entries.py:50` 现状是无条件 `if current_user.is_admin: return True`，不含 `team_id IS NULL` 限定。按 `admin_domain` 统一后，admin 用 share 链接读**非成员 team entry** 由 **200 → 404** | `.agate-tmp/p2-arch-r3/probe_share_paths.py` 段 B：`?share=<team entry token>` 实测 admin **200** / 成员 **200** / 非成员 404 / 匿名 200 ⇒ 收敛后 admin 与"非成员"同结论 | 与 R4 **同源同方向**（admin 不得替代 team 规则），故接受该变更。**P3 必须有一条红灯锁住**（admin + `?share=` + 非成员 team entry → 404）；P7 逐条核对。**不在表四 48 格内**（表四无 `?share=` 路径），故不影响 BDD-2 判据 |
| **R10** | ~~BDD-2 与 L4 统一化冲突~~ → **已核实为非冲突** | `allow_local` 早退在 `:993`，位于三处 L4 检查（`:1010/1015/1017`）**之前** ⇒ 匿名请求走不到 `decide`，delete 列 3 格保持 200 | **无需缓解**（撤回原 `[SCOPE+]`）。实测：`.agate-tmp/p2-arch/probe_allolocal_order.py` 用例 ③（模拟改造后 `allow_local=True` 仍真删）/ 用例 ④（`allow_local=False` 匿名被拒）。**BDD-2 与 P1 均不改。** |

### 1.4 候选方案（三个，含一个被 D1 硬约束排除的）

> 场景类型判定：**系统架构**（多组件交互 / 数据流跨 4 个边界 / 凭证状态机复杂）。按方法论先画数据流再针对瓶颈设计替代拓扑。

**共同的数据流骨架**（三方案共享，差异只在"决策集中度"与"AS 归属"）：

```
请求 → [中间件放行面] → classify(凭证) → resolve Principal(user, credential, scopes)
                                        ↓
                            decide(action, resource) = L3 ∧ L2 ∧ L4
                                        ↓
                            资源读取 → 响应（404 防枚举不变）
```

瓶颈（数据流上的单点）有两个：**(a) `decide` 是否真实存在**（决定 L4 会不会继续散写）、**(b) AS 归属哪个进程**（D1 硬约束）。

#### 候选方案 A（选定）：「压缩式统一」

- 凭证判别收敛为**一个** `classify()`；L2/L3/L4 收敛为**一个** `decide()`；13 处散写全部改为调 `decide()`
- AS：**authlib `rfc6749` 核心 + 自写 Starlette 适配层**，装在**现有 FastAPI app** 内（D1 ②）
- 状态表三张，`user_id` 无外键（D1 ③）

**优点**：BDD-3（四层各有且仅有一个被指名的验证位置）**结构性成立**；R5 漂移从"两套逻辑"降到"一份规则 + 一个 adapter"；BDD-30/31/32 的合取式有唯一实现点，可被结构断言测试守住。
**风险**：改动面 13 处 L4 + 3 处判别点 → 回归面大；Q16 裁决会翻转 `test_share_team` 的既有断言（R4）。
**工作量**：高（≈ b1+b2+b3 三个批）。

**实测支撑（不是推测）**：
- authlib 1.9.10 wheel 解包：`integrations/` 无 `starlette_oauth2` / `fastapi_oauth2`，AS 侧只有 `flask_oauth2`（**165 行**）/ `django_oauth2`（**122 行**）〔实测〕
- `oauth2/rfc6749/authorization_server.py` 的 import 仅 `authlib.common.*` / `.authenticate_client` / `.endpoint` / `.errors` / `.hooks` / `.requests` / `.util` —— **0 次 flask / django 命中**〔实测〕
- 纯 venv（**无 Flask**）下 `from authlib.oauth2.rfc6749 import AuthorizationServer, ResourceProtector` + `grants.{AuthorizationCode,RefreshToken,ClientCredentials}` **全部 import 成功**〔实测〕
- `AuthorizationServer` 提供 `register_grant` / `register_token_generator` / `save_token` / `generate_token` / `create_authorization_response` / `create_token_response` —— **自定义 grant 与有状态 token 都是官方扩展点，不需 fork**〔实测〕
- 框架适配工作量锚点：`flask_oauth2/authorization_server.py` 的 `def` 只有 `init_app` / `load_config` / `query_client` / `save_token` / `create_oauth2_request` / `create_json_request` / `handle_response` / `send_signal` / `create_bearer_token_generator` / `create_token_generator` / `expires_in` + 一个 57 行的 `requests.py`〔实测〕

#### 候选方案 B：「分层保留」

- **不引入** `decide()`。保留 13 处散写 L4，只在 L2 加一层 `scope_guard(credential, action)` 前置检查
- AS：**自研**（不用 authlib），自写 PKCE + authorization_code + refresh 三流程（≈600-900 行）
- 凭证判别：保持现状的形状判别，只加 `at_` 前缀分支

**优点**（B 在某些维度确实更好）：① L4 零改动 → 回归面从 13 处降到 0，R4 不发生；② 不新增 authlib 依赖 → 无供应链与适配层风险；③ 工作量低约 40%。
**风险**：① **BDD-3 无法满足**（"四层各有且仅有一个被指名的验证位置"——L4 仍有 13 处）；② **BDD-32 无法满足**（`can_read_entry:97` 的 admin 短路仍在，`decide` 不存在就无法把 admin 从 L4 早退位置移出）；③ 自研协议违反 P12「优先复用成熟实现」，且 PKCE/refresh 轮换的边角错误代价是越权；④ R5 漂移依旧（后端仍 4 处判别 + Node 1 处）。
**工作量**：中（≈ b1 + b3'）。

#### 候选方案 C（被 D1 硬约束排除）：「Node 侧 AS」

- 用 MCP SDK **1.29.0** 的 `mcpAuthRouter(provider)` 在 **MCP Server（Node）进程**内承载 AS

**为什么先认真考虑它**（不是陪衬）：MCP SDK 实测**远超"含 auth"**——`dist/esm/server/auth/router.d.ts` 导出 `mcpAuthRouter` / `mcpAuthMetadataRouter` / `createOAuthMetadata` / `getOAuthProtectedResourceMetadataUrl`；`handlers/` 有 `authorize|metadata|register|revoke|token`；`middleware/` 有 `bearerAuth|clientAuth|allowedMethods`；`provider.d.ts` 定义完整 `OAuthServerProvider` 接口；`router.js:97/99` **已内置** `/.well-known/oauth-protected-resource` + `/.well-known/oauth-authorization-server`〔实测〕。这条路能省掉 authlib 适配层与全部 `.well-known` 工作量。

**排除依据（D1 含义 2，可判定）**：AS 落到 MCP Server 意味着 ① 用户**必须**先部署 MCP Server 才能用 OAuth → 违反 P3/P5「OAuth 可选、不启用时现有功能正常」；② AS 与用户表分属两进程两库（Node 读不到 SQLite 的 `users` 表而不引入新 IPC）→ 违反 D1 含义 3 的反向（把状态耦合到跨进程）；③ **部署单元 +1**（本可关掉的 MCP Server 变成 AS 的硬前置）→ 违反 D1 含义 2「不新增进程/端口/容器」。三条都是 D1 明文判据，不属"更完善"式扩边。

**但它留下一个可用结论**：MCP SDK 的 `client/auth.d.ts` 提供 `OAuthClientProvider` 接口 + `auth(provider)` + `selectResourceURL()` → **MCP 作为 OAuth Client 的侧已由 SDK 提供**，本任务 Node 侧只需实现 `OAuthClientProvider` 的 4 个存储方法，不需自研客户端流程。

#### 选择理由（为什么 A 不是"更好"，而是"唯一满足 BDD 的"）

| 判据 | A | B | 裁决 |
|---|---|---|---|
| BDD-3 四层唯一验证位置 | ✅ 结构性成立 | ❌ L4 仍有 13 处 | A |
| BDD-32 admin 不短路 L4 | ✅ `decide()` 存在即可移出早退 | ❌ 无 `decide()` | A |
| P12 复用成熟实现 | ✅ 协议逻辑复用 authlib | ❌ 自研 600-900 行协议 | A |
| 回归面 / 工作量 | ❌ 13 处 + R4 翻转 | ✅ 0 处 | **B** |
| 供应链风险 | ❌ +1 依赖（authlib 1.9.10） | ✅ 无新依赖 | **B** |

**权衡结论**：B 在"工作量"与"依赖风险"两维**确实优于** A，A 在"BDD 合规性"两维优。这是真权衡，取舍点在于：**BDD-3 与 BDD-32 是 P1 基线（不可改），工作量不是**。选 A。同时把 B 的优势吸收进 A 的两条设计里：
1. **A 的回归面用批切分压住**（b2 单独一批 + 完整性红灯）；
2. **authlib 装不上 / 版本漂移的退路显式声明**：`PeekOAuth` 的 AS 实现被 `starlette_adapter.py` 单一模块隔离，若 authlib 不可用，退化路径是"仅 L2/L3/L4 交付 + OAuth 端点返回 503 + `oauth.enabled` 强制 false"——**不影响 M1/M2 的价值**。

---

## 2. Q1–Q16 逐条裁决（16 条全部裁决完毕）

> 每条格式：**裁决** / 依据（含本轮实测）/ 落点。

### Q1 四类凭证如何无歧义区分？判别失败如何不降级？

**裁决**：显式类型判别（前缀 + 结构 + 精确匹配三档优先级），**判别失败统一返回 `None`（= 匿名），绝不"当作某类强行验证"**。

判别表（`security/credential.py` 单点定义）：

| 序 | 载体位置 | 判定条件 | kind |
|---|---|---|---|
| 1 | `X-API-Key` / `Authorization: Bearer` | `startswith("pv_")` | `API_KEY` |
| 2 | `Authorization: Bearer` | `startswith("at_")` | `OAUTH_ACCESS_TOKEN` |
| 3 | `Authorization: Bearer` | 3 段且 base64url 字符集 | `SESSION_JWT`（decode 后校验 `typ`） |
| 4 | `X-API-Key` / bare `Authorization` | **精确等于** `config.server.api_key`（非空时） | `MASTER_KEY` |
| 5 | `?share=` query | 非空 ≤64 字符 | `SHARE_TOKEN` |
| 6 | `Cookie: peekview_share_<slug>` | `token_prefix` 8 字符 | `SHARE_COOKIE` |
| 7 | `Cookie: peekview_token` | 先过第 3 档结构判别，**不过则忽略** | `SESSION_JWT` / `None` |
| — | 其余一切 | — | `None` |

**依据（本轮实测）**：
- 〔MV-E〕`Cookie: peekview_token=totally-garbage-not-a-jwt` → `/auth/me` **401**（当匿名，非 5xx）；`Bearer not.a.jwt.at.all`（3 段）→ **401**。⇒ **"判别失败不降级"现状已成立**，BDD-10 不是新增能力而是**保持性质**。Q1 的价值在于把"隐式形状判别"变成单点显式表，消除 P1 §4.2 的 6 个互不知情判别点。
- cookie 分支现状 `auth.py:158-161` 把任意值直接赋给 `jwt_token`（A2）——它"恰好安全"是因为 `decode_access_token` fail-open 到 None。改成先判别后，该路径由"依赖下游失败"变成"上游显式忽略"。

**落点**：M1 全部。`typ` claim 与 `aud` 见 Q9/Q12。

#### Q1 补充（r2 新增，回应 eng-review N4）——`at_` OAuth token 的四项校验落点（BDD-9）

**为什么必须补**：Q1 的判别表只按 `at_` **前缀**识别类型，识别之后**如何校验签名 / `exp` / `aud` / `iss` 全文未定义**。而 BDD-9 是安全核心判据：**无效 OAuth Token 不得退化为匿名并读到公开资源**。（现状 `decode_access_token` 只做 `jwt.decode(..., algorithms=["HS256"])`——**实测 `auth.py:132` 无 `audience=` 参数、无 `issuer=` 参数**，即 aud/iss 完全未校验。）

**四项校验的落点与失败返回（`oauth/store.py::resolve_access_token()`，由 `classify()` 的第 2 档调用）**：

| # | 校验项 | 在哪一层做 | 判据 | 失败返回 |
|---|---|---|---|---|
| ① | **签名/结构** | `oauth/store.py` 用 AS 自己的签名校验（`python-jose`，与 AS 签发同源；**先按 `token_hash` 查库拿到该 token 的 `grant_id`，再用库里的 `token_hash` 比对**——有状态校验天然覆盖"签名被改"因为 hash 不匹配） | 库中存在 `token_hash = sha256(raw)` 且 `revoked_at IS NULL` | `None` → `classify` 返回 `None` → 上层按**未认证**处理 ⇒ 401/404（**不是** `Anonymous` 降级） |
| ② | **`exp`** | 同上：读 `oauth_tokens.expires_at` 列（**库里的事实**优先于 JWT 自带的 `exp`，避免"JWT 未过期但库已撤"的窗口） | `now < expires_at` | `None` → 同上 |
| ③ | **`aud`** | 校验 JWT claim `aud == "peekview-api"`（与 Q11 给会话 JWT 定的 `aud` 同值；M5 的 token exchange 换出的下游凭证就是这个 aud） | 精确相等（不做前缀/包含匹配） | `None` → 同上 |
| ④ | **`iss`** | 校验 JWT claim `iss == config.oauth.issuer_url`（**默认由 `server.base_url` 推导**，见 §2.10；推导规则在 `oauth/wellknown.py` 与校验侧**同源**，防漂移） | 精确相等 | `None` → 同上 |

**关键的"不降级"保证（BDD-9 的字面要求）**：`classify()` 遇到 `at_` 前缀就**必须**进 `OAUTH_ACCESS_TOKEN` 分支。该分支的四项校验**任一失败都返回 `None`（= 无凭证），绝不回落到"当作匿名"**。区别在于：**匿名是"本来就没带凭证"，降级是"带了无效凭证却按没带处理"**——两者在授权结果上可能相同（都读不到私有），但 BDD-9 要防的是**公开资源也能读到**这个后果。⇒ 落点规则：**`at_` 前缀命中后，校验失败必须走 `AuthenticationError`（401），不得返回 `None` 让端点当匿名继续跑**。

> **注**：`classify()` 的其它档（`pv_` / JWT / share）失败后返回 `None` 是既有正确行为（MV-E 已证）；**唯独 `at_` 档**因为"它明确宣称自己是 OAuth token"，校验失败必须显式 401。这条差异**必须在 `credential.py` 里写成一个显式的分支注释 + P3 红灯用例**，否则 P4 会照其它档的 `return None` 写。

**P3 红灯集（BDD-9 的四变体 + 一个正例）**：
- `at_` + 签名被改（篡改 payload 后重签成随机密钥）→ **401**
- `at_` + `exp` 已过（库里 `expires_at` 置过去）→ **401**
- `at_` + `aud="other-api"` → **401**
- `at_` + `iss="https://evil.example"` → **401**
- 正例：四个字段全对 → 200（证明不是"永远 401"的假绿）
- **额外一条（BDD-9 的字面判据）**：上述四个无效变体请求一个**公开** entry 的 read → **不得 200**（防"降级成匿名读公开"）

**落点**：`oauth/store.py::resolve_access_token()` + `security/credential.py` 的 `at_` 分支；BDD-9、BDD-23。

### Q2 无状态 Token 如何做到可验证的即时撤销？是否必须引入有状态校验？多实例如何传播？

**裁决**：**引入有状态校验**——OAuth access token 每请求查 `oauth_tokens` 一行（按 `token_hash` 唯一索引）。**不做任何内存缓存**。多实例传播问题因此**不存在**（SQLite 单文件 + WAL，所有进程读同一行）。

**依据（本轮实测，量化）**：
- 现状 `/auth/me` via JWT = **1.51 ms/req**（每请求 1 次 `users` 行查询）；via `pv_` = **1.53 ms/req**（1 次 `api_keys` 行 + SHA256）〔MV-G〕⇒ **两条既有凭证路径本来就每请求查库**。加第 3 类凭证的 1 次索引查询是**同量级**，不是新增架构代价。
- 三条既有撤销参照全是"查库"模型（P1 §1.5：disable→401、撤销 Key→401、撤销 share→404，均立即）⇒ OAuth 沿用同一模型，语义一致。
- 登出/改密不吊销（〔MV-G〕E1/E3：登出后旧 JWT 仍 200）⇒ **现状唯一的撤销路径就是 disable 用户**。OAuth 若照抄"无状态 + 无吊销"就是把 P1 §1.5 U11 的缺口复制到新凭证上。

**为什么不缓存**：缓存会引入"缓存延迟"这个 C22 争议点（P0 U4 承认阈值未定），且需要跨实例失效广播（多实例未验证，P1 §1.5 U8 补注）。1.5ms 的代价换"撤销零窗口 + 无传播问题"是净收益。

**落点**：`oauth/store.py::resolve_access_token()`；BDD-20/21/22。

### Q3 `EntryShare` 复用泛化成 Grant，还是另建 Grant 体系？双语义漂移如何避免？

**裁决**：**第三选项——`EntryShare` 判为 Grant 类的一个既有实现，但本次不泛化其表结构**。漂移防护靠 **Grant 协议（duck-typed adapter）**，不靠统一表。

**依据（本轮实测，MV-C）**：
- `EntryShare` 六项 Grant 特征齐全且**有状态**：`entry_id`（资源范围）/ `expires_at`（有效期）/ `max_views`+`view_count`（用量上限，每次验证自增，实测 `view_count=1`）/ `created_by`（授予者）/ `revoked_at`（可撤销）
- 实跑完整生命周期：anon 读私有 entry 干净 jar = **404**（基正确）→ `POST /shares` = 201 得 `share_url` → `?share=<token>` = **200** → 同 jar 不带 token = **200**（share cookie 单独即放行）
- 泛化代价：改 5 处消费点（`api/entries.py:299/332/558`、`api/files.py:527/567`）+ schema 迁移 + 重写 `verify_share_token`/`verify_share_cookie` 的 `view_count+1` 语义 ⇒ 远超 D4 授权范围

**避免双语义漂移的具体机制**（这是本裁决的实质）：

```
security/grant_model.py           # 协议（只读属性，不是基类）
  class GrantProtocol:  resource_key / granter_id / is_expired() / is_exhausted() / is_revoked()
  class GrantLifecycle: check(grant) -> GrantState        # 三态检查的唯一实现

oauth/store.py::OAuthGrantAdapter   ← 映射 oauth_grants 表
share_service.py::EntryShareAdapter  ← 只读属性映射 EntryShare 的既有列（零表变更）
```

⇒ 撤销判定逻辑**单源**（`GrantLifecycle`），存储各自。漂移面从"两套完全独立的实现"降到"两个 adapter 的属性映射"，且 `GrantLifecycle` 有单测可守。

**落点**：`security/grant_model.py` + 两个 adapter；BDD-5、BDD-20。

#### Q3 补充（r2 新增，回应 eng-review N4）——六元关系四问表（BDD-4 的判据落点）

**为什么必须补**：原设计只在 `docs/architecture/authz-model.md` 的交付内容里提了"六元关系"，**没给出 BDD-4 要的"每元四问各有唯一答案"**。BDD-4 的判据正是「对六类实体逐一提问『由谁创建 / 归属谁 / 生命周期由谁终止 / 权限边界是什么』⇒ 六个问题各有唯一答案且互不冲突」。下表是 P4 写该文档时的**权威内容源**（档文只是它的落成形态）：

| 实体 | 由谁创建 | 归属谁 | 生命周期由谁终止 | 权限边界是什么 |
|---|---|---|---|---|
| **User** | 自助注册（`POST /auth/register`，首个用户自动 admin，`api/auth.py:58`）或管理员创建 | 自身（`users.id` 是主键，**不归属任何其它实体**） | 管理员 disable / delete（`is_active=False` / 行删除） | 其全部权限由 L3（`is_active` + 授权域）表达；**用户不携带任何资源范围** |
| **Credential** | 各 kind 各自的签发者：`SESSION_JWT`=登录端点；`API_KEY`=`POST /apikeys`；`OAUTH_ACCESS_TOKEN`=AS 令牌端点；`MASTER_KEY`=部署配置（`PEEKVIEW_SERVER__API_KEY`）；`SHARE_TOKEN/COOKIE`=share 端点 | **必属于一个 User**（`MASTER_KEY` 例外：实例级、无 user 绑定） | 各自的撤销路径：JWT=过期/用户禁用；API Key=撤销/过期；OAuth token=`revoked_at`（Q2）；MASTER_KEY=改配置；share=撤销/用尽/过期 | **由 `normalize_scopes(credential)` 归一后的 scope 集**决定（§2 Q4 归一表）；`MASTER_KEY` = 实例级旁路，不受用户体系约束 |
| **Client** | 管理员（`POST /api/v1/admin/oauth/clients`）或 DCR（仅 `client_registration=dynamic` 时） | **不归属任何 user**（客户端是"应用"，不是"用户的资源"）——这是与 Credential 的关键区别 | 管理员删除；无过期概念 | 其可请求的 scope ⊆ `PeekOAuth.allowed_scopes`；`redirect_uris` 白名单是硬边界 |
| **Grant** | **AS**（仅在用户于确认页同意时创建；`EntryShare` 是它的既有实现，Q3） | **属于 User**（`user_id`）**且指向一个 Client**（`client_id`）——**两方归属，但创建权在用户**（用户同意才产生） | 用户撤销（`DELETE /api/v1/auth/oauth/grants/{id}`）、管理员实例级撤销、过期、refresh 重放触发链撤销 | scope 集 ⊆ 该 Client 被允许的 scope ∩ 该用户在 L3/L4 下的实际能力（I1 交集非并集）；**Grant 绝不覆盖 Q13 的「不可授予」组** |
| **Scope** | **不是持久实体**（无表、无 CRUD）——由 AS 在签发时写入 Grant/token 的字符串标签 | 无归属（它是**权限标签**本身） | 随承载它的 Grant/token 一起终止 | 取值域 = Q13 推出的 `{read, write, share, delete}` 4 类（58 API 全表推导）；**不可授予组不入 scope 域** |
| **Resource** | 用户（`POST /entries`、`POST /teams`） | **属于 owner**（`owner_id`）；team 资源额外归属 team（`team_id`） | owner 删除、管理员删除、TTL 过期（`expires_at`）、归档 | 由 **L4 `ResourcePolicy`** 表达（`is_public` / owner / team 成员 / admin 授权域 ∧ `team_id IS NULL`）；**不含任何凭证信息** |

**六问的"互不冲突"自查（BDD-4 的 Then 后半句）**：
- 「某实体既属于用户又属于 Client 且归属规则未定义」这个 BDD-4 明写的反例：**Grant 是唯一双归属者，但规则唯一**——创建权在 User（同意动作）、指向 Client（`client_id` 外键语义）、生命周期终止权在 User + 实例管理员。**没有第二个双归属实体。**
- **Credential 归属 User、Client 不归属 User** ⇒ 二者不会混淆（这条区分是"凭证 ≠ 客户端"的落地）。
- **Scope 无归属** ⇒ 不会被误当作资源。
- **C1–C3 / C6 的冲突点**：`Client` 的"不归属 user"与「用户自建 OAuth client」的排除（Q10「不提供」）一致，不矛盾。

**落点**：`docs/architecture/authz-model.md` 的「六元关系」节（P4/b2 交付，**须含上表 6×4 = 24 格**）；BDD-4。

### Q4 `pv_` 全权语义：保留现状 + 记风险，还是提供**可选**限权能力？

**裁决**：**两者都做**——保留现状（默认全权）+ 显式记风险 + **提供可选限权**（新增 `ApiKey.scopes` 可空列，NULL = 全权 = 现行为）。

**依据**：
- D4 边界：① 保留兼容 ② 不强制引入 Key Scope ③ 不要求改造成 Grant。D5 的可行空间明写"保留现状显式记风险"**或**"提供可选限权 Key"。选两者并集是 D5 明文允许的。
- 为什么加列而不加表：加可空列是幂等 `ALTER TABLE ADD COLUMN`，零迁移；`verify_api_key` 返回 `(User, ApiKey)` 时**调用方已丢弃 ApiKey 对象**（`auth.py:184` `user, _api_key_obj = ...`）〔实测〕⇒ L2 信息**已存在**，只需在 `get_current_user` 里接住它并交给 `credential_limit`。
- 为什么**不**默认收窄：P1 §2.6.5 明写"`pv_` 语义变更是破坏性变更"，现有脚本/CLI/外部集成会断裂。

#### Q4 补充（r2 修订，回应 P2-review-eng 的 B1）——`scopes` 归一表：两种 `None` 必须分开

**矛盾是什么**：修订前设计对 `scopes is None` 给了**两个互斥**语义——判定侧（§1.1:80 / Q16:540 / §7.3:710）写「缺失 → False」（I2 缺省拒绝），存储侧（Q4:306 / §1.1:111 / Q11:422）写「`ApiKey.scopes` NULL = 全权 = 现行为」。而 `ALTER TABLE api_keys ADD COLUMN scopes TEXT DEFAULT NULL` ⇒ **存量 `pv_` key 的 `scopes` 就是 NULL** ⇒ 按判定侧全部失权 ⇒ 直接违 BDD-38（现有 `pv_` 无需重签）与 BDD-11（用该 Key 访问需认证端点 → 200）。且全文**未定义** `SESSION_JWT` / `MASTER_KEY` 两类凭证的 `scopes` 从哪来。**修法：给出一个不矛盾的语义并全文统一——关键是引入"按 `kind` 归一"这一层，把 `None`（未设置/兼容）与 `frozenset()`（显式空 = 全拒）分开。**

**归一层（`security/credential_limit.py::normalize_scopes()`，唯一实现）**：

| 凭证 `kind` | `scopes` 来源 | 该 kind 的 `None` 含义 | 归一结果 |
|---|---|---|---|
| `SESSION_JWT` | **不是列值**：`resolve_principal()` 赋 `ALL_SCOPES`（会话 = 用户身份即全权） | n/a（**恒不为 None**） | `ALL_SCOPES` = `{read,write,share,delete}` |
| `MASTER_KEY` | **不是列值**：实例级旁路，`resolve_principal()` 赋 `ALL_SCOPES` | n/a（**恒不为 None**） | `ALL_SCOPES` |
| `API_KEY` | 读 `api_keys.scopes` 列（逗号分隔） | **`NULL` ⇒ `ALL_SCOPES`（兼容，Q4/BDD-38）**；`""`（空串）⇒ `frozenset()`（显式空 = 全拒） | 列值解析后的 `frozenset` / `ALL_SCOPES` |
| `OAUTH_ACCESS_TOKEN` | `token.grant.scopes`（AS 签发时写入） | **`None` ⇒ 拒绝（I2）**；`frozenset()` 亦拒（BDD-23） | `None` 或 `frozenset` |
| `SHARE_TOKEN` / `SHARE_COOKIE` | **硬编码** `frozenset({"read"})`（Q14） | n/a（**恒不为 None**） | `{"read"}` |

**归一表要回答的三件事（对应 eng-review 的 ①②③）**：

1. **存量 `ApiKey.scopes IS NULL` = 全权**（不是"无 scope"）。I2 与它如何自洽：**I2 的适用对象是 OAuth Grant 路径**（防"无 scope 被当无限 scope"这个**新**缺陷），不是既有 `pv_` 通道。D4 明文要求 `pv_` 保留兼容 ⇒ 两条规则作用域不同，在**归一层按 `kind` 分流**，互不覆盖。归一层把"凭证类型本身没有 scope 概念"（`SESSION_JWT` / `MASTER_KEY` / `SHARE_*`，恒不为 None）与"有 scope 字段但为空"（`API_KEY` 空串 / OAuth 空集，⇒ `frozenset()` ⇒ 全拒）显式区分开。
2. **`SESSION_JWT` / `MASTER_KEY` 的 `scopes` 从哪来**：**不是从任何列读**，由 `resolve_principal()` 在构造 `Credential` 时赋 `ALL_SCOPES` 常量。⇒ 它们**不走** I2 的 `None → False` 分支，也不会因库里缺列而失权。（会话 JWT 的安全性由"用户身份本身"承担；master key 是"绕过用户体系"的实例级凭证，§1.2 已登记其语义。）
3. **`credential_limit` 如何容纳两类情况**：形参入 `Credential`，第一步就调 `normalize_scopes(credential)`：**先按 `kind` 归一，再看结果是否为 `None`**。归一后仍 `None` ⇒ 拒绝（I2）；归一后是 `frozenset()` ⇒ `required_scope ⊄ ∅` ⇒ 拒；归一后是 `ALL_SCOPES` ⇒ 放行。⇒ 「无 scope 概念」与「有 scope 但为空」**在归一表里就分开了**，`credential_limit` 只有一条判定路径。

**全文统一落点**（修完各处表述一致）：§1.1:80（L2 行已改为引用本表）/ §1.1:111（`ApiKey.scopes` 行）/ §2 Q4（本表）/ §2 Q11（迁移与兼容）/ §2 Q16（`CredentialLimit` 形式化）/ §7.3（I2 一致性声明）/ §6 完成标志（新增归一矩阵测试项）。

**P3 必须覆盖的表驱动矩阵**（eng-review §6 测试缺口 2）：`kind × (None / frozenset() / {"read"} / ALL) × 4 个 action` ⇒ 至少 `API_KEY(NULL)` / `API_KEY("")` / `API_KEY("read")` / `OAUTH(scopes=None)` / `OAUTH(scopes=∅)` / `OAUTH({"read"})` / `SESSION_JWT` / `MASTER_KEY` / `SHARE_TOKEN` 九种输入。

#### B1 验收证据（自己实现归一表 + 实跑 17 条矩阵）

- 脚本：`.agate-tmp/p2-arch-r2/b1_scopes_matrix.py`（纯代码逻辑，无外部系统依赖）
- 运行：`backend/.venv/bin/python .agate-tmp/p2-arch-r2/b1_scopes_matrix.py` → **exit 0**
- 结果：**17/17 全部符合**。关键三条：① 存量 `pv_`（列 `NULL`）读/写/删**均放行** ⇒ BDD-38 未被破坏；② OAuth `scopes=None` 与 `scopes=∅` **均拒** ⇒ BDD-23 / I2 成立；③ `API_KEY` 列值 `""`（⇒ `frozenset()`）**拒**、`NULL`（⇒ `ALL_SCOPES`）**放行** ⇒ 「显式空」与「未设置」确实被分开。

**落点**：`models.py` `ApiKey.scopes`；`credential_limit`；BDD-12、BDD-38。

### Q5 MCP 四类部署场景各自认证方式？是否需要 stdio？

**裁决**：

| 场景 | 网络边界 | 认证 | 理由 |
|---|---|---|---|
| **本机回环** | 同 host，回环 | `pv_` **或** OAuth（用户选） | 不放宽也不强求；`pv_` 零配置可用是 `make debug` 路径的现实要求 |
| **局域网** | 同 LAN，可信网络 | 同上 | 「网络位置 ≠ 传输协议」（P0 4.2），同协议同选项 |
| **远程** | 跨网络 | **OAuth 必须**（PKCE，public client） | token 过网络，`pv_` 长期有效且全权，暴露面不可接受 |
| **第三方托管 MCP Client** | 不信任 | **OAuth 必须** + `redirect_uri` 严格白名单 | 同上 + 防开放重定向 |

**stdio：不引入**（BDD-37）。依据：`grep StdioServerTransport` src **零命中**〔P1 A11 + 本轮复核〕，传输只有 `StreamableHTTPServerTransport`（`server.ts:198`）；stdio 无网络边界概念，会绕过整个 OAuth 模型（无 redirect_uri / 无 bearer 载体），引入须独立产品需求。

**落点**：`docs/process/oauth-deployment.md` 场景矩阵；`PeekOAuth.client_registration` 策略；BDD-33、BDD-37。

### Q6 下游凭证：token exchange？按场景分凭证？MCP 作为独立 RS 后再取下游凭证？

**裁决**：**MCP 作为独立 RS，用标准 `refresh_token` grant 换取 `aud=peekview-api` 的下游凭证**（不用 RFC 8693 token exchange）。

数据流：
```
用户 → 授权 MCP Server（client_id=mcp，aud=mcp）→ MCP 持 refresh token
MCP Client → MCP Server：MCP Server 自己的凭证（非透传）
MCP Server → PeekView API：用 refresh token 换 aud=peekview-api 的 access token（短 TTL）
```

**为什么不用 RFC 8693**：`refresh_token` grant 是 authlib 现成 grant（`grants/refresh_token.py`，本轮实测存在），换出的 token 天然由 AS 签发、audience 天然是资源服务器 ⇒ BDD-34（出站凭证 ≠ 客户端原始凭证）与 BDD-6（跨资源拒绝）自然成立，**零自研协议**。RFC 8693 需要新增 `grant_type` 与 `subject_token` 校验，收益仅是"保留原始 token 的 audience 信息"，本场景不需要。

**依据**：`client.ts:39` / `:136` 两处原样转发（P1 A12 更正）；MCP 规范（2026-07-28）明文 "The MCP server MUST NOT pass through the token it received from the MCP client"。`client.ts:222 fetchEntryRaw` 无凭证出站——**不属转发点**，登记入威胁面但不改。

**落点**：M5；BDD-34、BDD-6、BDD-23。

### Q7 组件选型：Python 侧与 Node 侧各选什么？须计入框架适配工作量

**裁决**：

| 侧 | 选型 | 工作量（实测锚点） |
|---|---|---|
| **Python（AS + RS）** | authlib **1.9.10** 的 `oauth2/rfc6749` 核心 + **自写 Starlette 适配层** `oauth/starlette_adapter.py` | 适配层目标 ≤ **200 行**（锚点：flask 集成层 165 行 + `requests.py` 57 行，本轮实测行数） |
| **Node（MCP 作为 OAuth Client）** | MCP SDK **1.29.0** 的 `client/auth`（`OAuthClientProvider` 接口 + `auth(provider)` + `selectResourceURL()`），**不自建 AS** | 实现 4 个存储方法（`clientInformation` / `tokens` / `saveTokens` / `redirectToAuthorization`） |
| **Node（MCP 作为 RS 的判别）** | 与后端同源规则（`credential.ts`），不用 SKD 的 server auth | ≈40 行 |

**依据（本轮实测，纠正 P0/P1 的两处口径）**：
1. authlib AS 侧集成**只有** `flask_oauth2` / `django_oauth2`，**无** `starlette_oauth2` / `fastapi_oauth2` ⇒ P0 §8.1.1 **成立**（本轮独立复核）
2. 但 `rfc6749/authorization_server.py` 的 import **0 次** flask/django 命中；**纯 venv（无 Flask）下导入全部成功** ⇒ "协议逻辑复用、框架适配自写"**成立**
3. **P0/P1 的「MCP SDK ≠ 完整 AS」口径需修正**：MCP SDK 1.29.0 提供 **Express 系 AS 路由骨架 + 完整 `OAuthServerProvider` 接口 + `.well-known` 内置**，远不止"含 auth"；它缺的是 **provider 实现**（授权逻辑/存储/用户体系）。但它**只能在 Node 进程内生效**，故不能作为 PeekView（Python）的 AS —— 这是 Q7 的关键分叉点，也是候选方案 C 被 D1 排除的实质原因。
4. authlib 的 `jose` 模块已 deprecated（提示改用 `joserfc`）——本任务只用 `python-jose`（已是依赖，`jose 3.5.0`），**不引入 authlib.jose**，避免新增第二个 JWT 库。

**落点**：`oauth/starlette_adapter.py`；`packages/mcp-server/src/oauth-provider.ts`；C7。

### Q8 CSRF 与授权确认流程如何保护？（现状零机制）

**裁决**：**服务端 synchronizer token（一次性校验值）+ Origin 校验双道**。

机制：
1. `GET /oauth/authorize?...` → AS 创建 pending 授权请求行（本来就要建，用于存 `code_challenge`/`redirect_uri`），**同批生成** `csrf_token` 写入该行的 `csrf_token_hash` 列 + 通过响应头/页面注入交给前端
2. `POST /oauth/authorize/consent` → 要求 `X-CSRF-Token` header；AS 比对 `hash(header) == 该 pending 行的 csrf_token_hash`，且**该行必须处于 pending 状态**（消费即置 used）
3. 第二道：`Origin`（无则 `Referer`）host 必须 ∈ `server.cors_origins` 或同源

**为什么不用双提交 Cookie**：双提交的强度依赖"攻方读不到 cookie"，但本项目**无子域隔离**（`cors_origins` 默认单值），一旦 XSS 即可读写 cookie；synchronizer token 与 session 绑定在服务端，不依赖浏览器 cookie 可读性模型。
**为什么不用独立 session 表**：pending 授权请求行本就是必需（存 PKCE challenge），加一列成本为零。

**依据（本轮实测，MV-F）**：现状 `Origin: https://evil.example` + 受害者 `peekview_token` Cookie 的 PATCH → **200 成功改数据**；同源对照也是 200。⇒ 现状**零服务端跨源校验**，BDD-45 的反向对照（"移除该校验后同一请求变为成功"）在现状下**退化为恒成功** ⇒ 校验点必须新建，不能"加固已有"。

**落点**：`oauth/csrf.py`；`OauthConsentView.vue` 的 `X-CSRF-Token`；BDD-45、BDD-42。

### Q9 Token 生命周期：有效期、是否 refresh、轮换策略（成对裁决）

**裁决（成对，六项同生共死）**：

| 项 | 值 | 与其它项的关系 |
|---|---|---|
| access token 有效期 | **3600s（1h）** | 短 → 缩小"无撤销"窗口；但**因为有 Q2 有状态撤销，短 TTL 是纵深防御而非主防线** |
| refresh token 有效期 | **30d 滑动** | 长 → BDD-36 端到端不需要每小时重授权 |
| 是否 refresh | **是** | 若否，1h 后用户必须重走授权页 ⇒ BDD-36 的"端到端实跑"体验不可接受 |
| refresh 轮换 | **是**（每次 refresh 签发新 refresh token 并作废旧值；旧值重放 → 撤销整条 grant 链） | RFC 6749 §10.4 推荐；若否，30d refresh 泄露即长期有效 |
| access 落库 | **是**（hash + grant_id + expires_at + revoked_at） | Q2 有状态撤销的前提 |
| 缓存层 | **无** | 无缓存 → 撤销零窗口、无跨实例传播问题（R7） |

**为什么必须成对**：P1 明确"旧方案（TPV0105）在此自相矛盾过"。矛盾形态是"短 access（利于撤销）+ 无 refresh（体验崩）"或"长 access（体验好）+ 声称即时撤销（安全崩）"。本裁决的**自洽性判据**：*"任一时刻用户被撤销授权后，其手上所有凭证在**同一次后续请求**内失效"* —— 1h TTL 与 30d refresh + 有状态撤销同时满足它（撤销后不需等 TTL）。

**落点**：`PeekOAuth.access_token_ttl_seconds` / `refresh_token_ttl_seconds`；`RefreshTokenGrant` 的轮换钩子；BDD-20/21/22。

### Q10 管理员配置边界：哪些实例级、哪些用户级？关闭 OAuth 的实例如何表现？

**裁决**：

| 级别 | 项 | 落点 |
|---|---|---|
| **实例级**（`PEEKVIEW_OAUTH__*`） | `enabled`（默认 **false**）、`issuer_url`（默认空 → 由 `server.base_url` 推导）、`client_registration`（`disabled` \| `dynamic`，默认 `disabled`）、`allowed_scopes`（默认 `["read","write"]`）、`access_token_ttl_seconds`（3600）、`refresh_token_ttl_seconds`（2592000）、`allow_public_clients`（默认 false） | `config.py::PeekOAuth` |
| **用户级** | 「已授权应用」列表 + 撤销（`GET /api/v1/auth/oauth/grants`、`DELETE /api/v1/auth/oauth/grants/{id}`）；`/settings?tab=authorized-apps` | 新 router + `AuthorizedAppsTab.vue` |
| **不提供** | 用户自建 OAuth client（用户不是管理员） | 与 P11「实例管理员管理服务级配置」一致 |

**关闭 OAuth 的实例表现（BDD-24 的判据）**：
- `create_app()` 内**单点条件装配**：`if config.oauth.enabled: _setup_oauth(app)` —— 不进入则 ① 零路由注册 ② 零中间件 ③ `_run_migrations` 中三表创建也走同一开关
- **公共行为完全一致**：`classify()` 的 `at_` 分支存在但永不命中（无签发者）⇒ 无需分支
- 证据形式（BDD-24 要求"以路由表与启动日志为证据"）：P3 红灯断言 `len([r for r in app.routes if "oauth" in r.path]) == 0` 且 `app.state.oauth_service is None`

**落点**：`config.py`；`main.py:435-444`；BDD-24、BDD-27。

### Q11 迁移与兼容：现有 `pv_` 用户如何不受影响？旧 Token？回滚路径？

**裁决**：**零数据迁移**。

| 既有对象 | 处理 |
|---|---|
| `users` / `entries` / `team_members` / `entry_shares` 表 | **完全不改** |
| `api_keys` 表 | 只**新增** `scopes TEXT DEFAULT NULL` 可空列（幂等 `ADD COLUMN`）。**列 `NULL` = 全权 = 现行为**（归一表见 §2 Q4 补充：`NULL` → `ALL_SCOPES`，`""` → `frozenset()`；`None` 与 `frozenset()` 语义分开）⇒ 现有 `pv_` **无需重签、无需迁移**（BDD-38） |
| 会话 JWT | payload 新增 `typ` / `aud`；**无这些 claim 的旧 token 缺省视为 `session`/`peekview-api`** ⇒ 存量 cookie 继续有效 |
| 旧 OAuth Token | **不存在**（本任务首次引入 OAuth） |
| 新增 3 表 | `CREATE TABLE IF NOT EXISTS` 幂等；`user_id` 普通整数列，无外键（§5 MV-4） |
| **回滚路径** | `PEEKVIEW_OAUTH__ENABLED=0` → 回到完全现状（三表留在库里无害、`ApiKey.scopes` 留 NULL 无害、`typ` 缺失兼容）。**无需 down-migration** |
| 降级路径 | authlib 不可用 → `oauth.enabled` 强制 false + 端点 503，M1/M2 价值不受影响（§1.4 A 的退路声明） |

**`P1-review` WARNING-新4（BDD-28 尾句两分支互斥）的裁决**：见 §5 MV-4——AS 三表 `user_id` **不建外键**，两条断言同时成立。

**落点**：`database.py::_run_migrations`；`models.py`；`docs/process/oauth-deployment.md`；BDD-38、BDD-28。

### Q12 四层关系各在哪一层代码验证？Python/Node 两端如何不漂移？

**裁决（每层**有且仅有一个**验证位置）**：

| 层 | 唯一验证位置 | 判据 |
|---|---|---|
| **L1 身份认证** | `security/credential.py::classify()` + `auth.py::resolve_principal()` | "这个请求是谁" |
| **L2 凭证与授权关系** | `security/credential_limit.py::credential_limit()` | "这个凭证被授予了什么" |
| **L3 用户资源权限** | `security/user_permission.py::user_permission()` | "这个用户账户级能做什么" |
| **L4 资源访问决策** | `security/access_decision.py::decide()` **（唯一出口）** | "能否以这个身份访问这个资源" |

**L2 与 L3 不合并的判据（BDD-3 要求文中不出现"权限 = is_admin + scope"式表述）**：本设计里 `user_permission` 的输入**只有 `(user, resource, action)`**，`credential_limit` 的输入**只有 `(credential, action)`** —— 两者的输入集不相交，物理上无法合并成一行。

**两端不漂移的三道防线（R5 缓解）**：
1. **规则单源**：凭据前缀/判别表在 `docs/architecture/authz-model.md` 用一张表定义，`credential.py` 与 `packages/mcp-server/src/credential.ts` 都从该表抄常量；P3 加一致性测试（Node 测试读同一份 fixture JSON `tests/fixtures/credential-cases.json`，Python 测试也读它）
2. **不复制函数**：`test_t082_dedup.py` 的"全局唯一"断言扩展到 `classify`（原本守 `_looks_like_jwt`）——复制即变红
3. **架构适应度测试** `tests/test_tpv0107_fitness.py`：AST 断言 ①`auth.py` 内无 AS 路由/grant 持久化（BDD-26）②L4 判定只出自 `access_decision.decide`（grep 断言 `is_public or is_admin` 零命中）

**落点**：M1/M2 全部 + `tests/test_tpv0107_fitness.py`；BDD-3、BDD-33。

### Q13 Scope 粒度：以 58 API 为基准还是 6 MCP 工具为基准？同质风险组如何划分？

**裁决**：**以 58 API 为基准**。推出 **4 类**粗粒度 scope：`read` / `write` / `share` / `delete`。另有 4 类"显式不可授予"归组。

**为什么不能以 6 MCP 工具为基准**：MCP 只覆盖 58 的 **10%**（P1 §5.2 明证），按它推会天然漏掉 90% 的 API；且 `list_teams`/`get_entry`/`list_entries` 三个工具同属只读，按工具推会得出"一个工具一个 scope"的细粒度，违反 D4「不做先验细粒度」。

**全表推导（58 行逐条，`app.openapi()` 本轮实测 = 58 项，与 P1 §5.1 一致）**：

| Scope | 计数 | 操作 | 同质依据（风险维度） |
|---|---|---|---|
| `read` | **11** | `GET /entries`、`GET /entries/{slug}`、`GET /entries/{slug}/download`、`GET /entries/{slug}/files/{file_id}`、`GET /entries/{slug}/files/{file_id}/content`、`GET /entries/{slug}/files/{file_id}/render`、`GET /entries/{slug}/raw`、`GET /entries/{slug}/reads`、`GET /stars`、`GET /teams`、`GET /teams/{slug}` | 只读、无副作用、响应不放大访问面 |
| `write` | **10** | `POST /entries`、`PATCH /entries/{slug}`、`POST /entries/{slug}/star`、`DELETE /entries/{slug}/star`、`POST /teams`、`PATCH /teams/{slug}`、`POST /teams/{slug}/leave`、`POST /teams/{slug}/members`、`DELETE /teams/{slug}/members/{user_id}`、`DELETE /stars` | 改**用户自己**的资源，可回滚 |
| `share` | **3** | `GET /entries/{slug}/shares`、`POST /entries/{slug}/shares`、`POST /entries/{slug}/shares/revoke` | **对外放大访问面**：生成可交给匿名者的 token ⇒ 风险显著高于 `write`，必须单列（否则第三方 client 只需 `write` 就能把私有 entry 永久公开） |
| `delete` | **2** | `DELETE /entries/{slug}`、`DELETE /teams/{slug}` | **不可回滚**，单列 |
| **不可授予·账户** | 2 | `POST /auth/logout`、`GET /auth/me` | 账户自管，任何有效凭证天然拥有，**不需 scope** |
| **不可授予·禁止** | **16** | `admin/*`（9 项，含新增 3 项 `/admin/oauth/clients*` 不计入 58）、`apikeys/*`（4 项：`GET /apikeys`、`POST /apikeys`、`DELETE /apikeys/expired`、`DELETE /apikeys/{key_id}`）、`POST /auth/change-password`、`PATCH /auth/me`、`DELETE /auth/me` | 一旦授予即**提权**。**统一阻断出口**：`apikeys/*`（4）与 `auth` 敏感端点（3）走 `require_non_oauth_auth`，`admin/*`（9+3）走 `require_admin`（内置 `ensure_first_party_credential`），且 `DELETE /apikeys/{key_id}` 在 `decide()` 中标 `scope: forbidden`；`OAUTH_ACCESS_TOKEN` 调用上述 16+3 项一律 **403**，`SESSION_JWT`/存量 `pv_` 不受阻 |
| **匿名** | **14** | `POST /auth/login`、`POST /auth/register`、`GET/POST /config/*`(3)、`POST /captcha/*`(3)、`GET /`、`/health`、`/llms.txt`、`/metrics`、`GET /{path}`、`GET /{slug}/raw` | 无需凭证，与 grant 无关 |
| **合计** | **58** ✓ | | |

**MCP 6 工具映射（D4 要求的对照表另一半）**：

| MCP 工具 | 后端 API | 需要 scope |
|---|---|---|
| `create_entry` | `POST /api/v1/entries` | `write` |
| `publish_files` | `POST /api/v1/entries`（覆盖路径） | `write` |
| `get_entry` | `GET /entries/{slug}` + `/raw` | `read` |
| `list_entries` | `GET /api/v1/entries` | `read` |
| `delete_entry` | `DELETE /entries/{slug}` | `delete` |
| `list_teams` | `GET /api/v1/teams` | `read` |

⇒ MCP 只需 `{read, write, delete}` ⇒ **4 类足够**，无需为 MCP 单独造 scope。BDD-29 的"类别数不多于同质组数"成立（每个 scope 对应一个风险类别，无为单一操作造 scope）。

**落点**：`docs/architecture/authz-model.md` 的 58 行全表（BDD-29 判据源，P4 交付）；`PeekOAuth.allowed_scopes`；BDD-29、BDD-30。

### Q14 `EntryShare` 在 I1–I3 中的位置：是否需 scope？I2「缺省拒绝」如何与其既有放行行为共存？

**裁决**：**判它属 Grant 类 + 给它显式 scope（硬编码 `{"read"}`）+ 明确 I2 豁免的实质含义**。三选项中选第 1 项。

**为什么不冲突（这是本条的核心论证）**：I2 的本意是「**授权范围不可推导时**缺省拒绝」——防的是"什么都不说 = 什么都能做"（P1 §8.3 原文："现有 `pv_` 之所以危险，本质就是无 scope 被当作无限 scope"）。`EntryShare` 的范围**不是"不可推导"，而是"由资源主键精确表达且封闭"**：
- 一行 share 只对**一个** `entry_id` 有效
- `verify_share_token(entry_id, token)` 显式校验 `share.entry_id != entry_id → return None`（`share_service.py:207-208`，本轮读码确认）
- 故其 scope 可被 adapter 精确声明为 `{"read"}`（硬编码，因 share 语义就是"临时读"）

⇒ 它是"**scope 极窄但完整**"，不是"scope 为空"。I2 判据据此写成：`credential_limit` 在 **`normalize_scopes(credential) is None`**（该 `kind` 归一后**真缺失**）时返回 False；`EntryShare` 的归一结果恒为 `{"read"}`（非空）⇒ 不触发 I2。**注意形参是 `credential` 不是裸 `scopes`** —— 归一按 `kind` 分流（§2 Q4 补充），否则会与 `ApiKey.scopes` 的 NULL 兼容语义冲突。

**三选项对比（为什么选 1）**：

| 选项 | BDD-5 的"模型覆盖" | 现状行为 | 判定 |
|---|---|---|---|
| **① 补 scope 语义（选定）** | ✅ 在 Grant 协议中有位置 | **零变更** | 选定 |
| ② 给 I2 豁免并写明理由 | ❌ 模型里没有它的位置 ⇒ BDD-5 FAIL | 零变更 | 不满足 BDD-5 |
| ③ 判它不属 Grant 类 | ✅（但语义错） | 零变更 | **事实不成立**：六项 Grant 特征齐全（〔MV-C〕实测） |

**实测确认该路径真的在放行**（BDD-31 反例对照的基线）：anon 干净 jar 读私有 entry = **404**（防枚举正确）；`?share=<token>` = **200**；同 jar 仅靠 share cookie = **200**。⇒ 它是**无 scope 但能读私有资源**的既有路径，且现状 = 放行。

**落点**：`security/grant_model.py::EntryShareAdapter`（`scopes = frozenset({"read"})`）；BDD-5、BDD-31。

### Q15 `allow_local` 旁路（未认证即可删任意 entry）如何处理？

**裁决**：**按主 Agent 边界：不纳入本任务范围**。本设计只做三件事（并把"不做什么"写死，防 P4 顺手改）：

1. **登记为已知风险**（§1.2 第 1 行，含实测证据：无凭证 DELETE = 200 且真删）
2. **确保 L4 统一化覆盖 `delete_entry` 的*授权判定*段**：`entry_service.py:1010/1015/1017` 的三处检查改为 `decide(..., "delete", entry)`。
   **⚠️ 这不收敛旁路**：`allow_local` 早退分支在 `:993`，位于上述三处**之前** ⇒ 未设 `server.api_key` 时的匿名删除在 `:993` 就已 `return`，**永远走不到 `decide`**。
   ［本轮实测见 §7.1 用例 ③：模拟改造后 `allow_local=True` 仍真删成功］
   ⇒ 结论：`decide` 统一化只作用于**已解析出主体的请求**（授权用户 / `pv_` / OAuth token），**`allow_local` 旁路保持原行为，不在本次收敛范围内**，需另行裁决（P1 §7 Q15 已登记，本次按主 Agent 边界不处理）。
3. **明文禁止 P4 越界**：`api/entries.py:477` 的 `allow_local = no_server_auth and current_user is None` 赋值语句 **保留原样**；`entry_service.delete_entry` 的 `allow_local` 形参与 `:993` 早退分支 **保留原样**；不得"顺手修掉"、不得加日志告警后改行为、不得加配置开关。

**无副效应（原推断已撤回，见 §7.1）**：曾推断「L4 统一化后表四 delete 列 3 格会由 200 变 404、与 BDD-2 冲突」——**该推断错误**。`allow_local` 早退在 `:993`（三处 L4 检查之前），保留它即行为不变 ⇒ delete 列 3 格仍为 200，**BDD-2 与 L4 统一化不冲突，P1 无需改动**。实测证据见 §7.1（模拟改造后用例 ③ 仍真删成功）。

**为什么不在本次修**（诚实记录而非回避）：旁路改变的是 **local 模式部署语义**（未设 `server.api_key` 的部署允许匿名删除，可能是有意的单机便利）。收口它是产品/兼容判断，P1 §7 Q15 与主 Agent 裁决均已明示"属产品判断，不在本任务"。

**落点**：§1.2（已知不改项）+ §7.1（冲突已核实为非冲突）+ §7.3 边界声明第 1 条。**BDD-2 不受影响、P1 不改**。

### Q16 admin 在 I1–I3 中的位置：是"绕过 L4 的旁路"还是"合取式中一个可满足的因子"？

**裁决**：**admin 是 L3（`UserPermission`）的最高位因子，不是 L4 旁路、也不是 L2 短路项**。`ResourcePolicy`（L4）对 admin **仍然必须被求值**。

形式化（**r3 重写**：本节的 `<AUTHZ-SPEC>` YAML 块是**全文唯一的形式化来源**——P4 实现、P3 红灯、验收脚本都从这里取常量，禁止第二份副本。r2 的教训是「脚本与文档各写一份形式化」，导致脚本 24/24 全绿而设计原文实现 download 全拒）。

#### 2.16.1 形式化规格（`<AUTHZ-SPEC>`，唯一来源，机器可解析）

<!-- AUTHZ-SPEC-BEGIN -->
```yaml
spec_version: tpv0107-authz-4

# ── 动作词表（L3 的 USER_ACTIONS 由 user ⊕ account_only_no_scope 派生，不再手抄）──
actions:
  user: [read, download, write, share, delete, account]
  anonymous_base: [read, download]
  anonymous_config_augment: {write: "auth.allow_anonymous_create"}
  account_only_no_scope: [account]

# ── 动作 → scope（required_scope() 的定义；N5 的缺口在此闭合）──
# 注：`forbidden` 是 endpoints[].scope 的禁授哨兵标记（仅供 Z1 的非 OAuth 端点），不入 action_to_scope 与 scope_set
action_to_scope:
  read: read
  download: read
  write: write
  share: share
  delete: delete
  account: null
scope_set: [read, write, share, delete]

# ── 谓词词表（L4 只用这些；每个谓词的语义由 predicate_defs 唯一固定）──
predicate_defs:
  is_public: "resource.is_public is True"
  owner: "authority.user_id is not None and authority.user_id == resource.owner_id"
  team_member: "(resource.key if resource.kind == 'Team' else resource.team_id) is not None and authority.user_id in members_of(resource.key if resource.kind == 'Team' else resource.team_id)"
  team_owner: "resource.team_id is not None and authority.user_id == owner_of_team(resource.team_id)"
  admin_domain: "authority.scope == 'ALL' and resource.team_id is None"
  grant: "credential.kind is grant-class and resource.key in credential.resource_keys"
  live_star: "a live (tombstone_id IS NULL) star row exists for (resource.id, authority.user_id)"
  self_owned: "authority.user_id is not None and resource.owner_id == authority.user_id and resource.team_id is None"
  admin_unconditional: "authority.scope == 'ALL'"
  public_container: "authority.user_id is None and container.is_public is True and container.team_id is None"

# ── 资源形状 × 动作 → 授予谓词集（L4 档位；默认 status=active）──
kind_tier:
  Entry:
    read: [is_public, owner, team_member, team_owner, admin_domain, grant]
    download: [is_public, owner, team_member, team_owner, admin_domain, grant]
    write: [owner, admin_domain]
    delete: [owner, admin_domain]
    share: [owner, admin_domain]
  Team:
    read: [owner, team_member]
    write: [owner]
    delete: [owner]
    share: []
  ApiKey:
    read: [owner]
    delete: [owner, admin_domain]
  EntryReadStats:
    read: [owner, admin_unconditional]
  Container:
    write: [self_owned, team_member, team_owner, public_container]

# ── status=archived 时对 Entry 覆盖 kind_tier（其余 kind 无 status 概念）──
status_tier:
  Entry:
    read: [admin_unconditional, owner, live_star]
    download: [admin_unconditional, owner, live_star]
    write: [admin_unconditional, owner]
    delete: [admin_unconditional, owner]
    share: [admin_unconditional, owner]
    anonymous_guard: "authority.user_id is None => deny"

# ── 资源规则通过后仍可能被业务前置拒（400）——不属授权拒绝，不得与 404 混用 ──
business_preconditions:
  share:
    - "resource.status != 'archived'"
    - "resource.expires_at is None or resource.expires_at > now"

# ── expires_at 的作用域（实测：read 路径不生效，share 路径生效）──
expires_at_policy:
  read_paths: not_enforced
  share_paths: enforced
  entry_status_members: [active, archived, published]

# ── 无资源路径（X4）：decide() 的第二形态 ──
resource_none:
  rule: "allow = Authority.ok and CredentialLimit(credential, scope_action)"
  semantics: "资源不在场 => L4 无输入；只校账户门槛（L3）与凭证范围（L2）"
  row_filter: "列表与批量的逐行可见性复用同一 kind_tier 谓词集（resource_policy 单实现），不构成第二个 L4 出口"
  endpoints: ["GET /api/v1/entries", "GET /api/v1/teams", "GET /api/v1/stars", "DELETE /api/v1/stars"]

# ── 按失败层映射 HTTP 状态码（Z2）；L4 失败再查 deny_status[resource.kind] ──
layer_status:
  L3: 401   # 未认证 / allow_anonymous_create=False / 禁用用户 / 无效 at_
  L2: 403   # OAuth scope 缺失或不足 / forbidden 端点被 OAUTH_ACCESS_TOKEN 调用
  L4: deny_status

# ── L4 失败状态码映射（X3 / Z2）；decide() 返回 Decision(allow, failed_layer, reason) ──
deny_status:
  Entry: 404
  Team: 404
  ApiKey: 403
  EntryReadStats: 404
  Container: 422

# ── decide() 之前的既有早退（不由 L4 决定，P4 见到一律不改，见 Q15/§7.1）──
early_returns:
  - id: allow_local_delete
    at: backend/peekview/services/entry_service.py:993
    when: "not config.server.api_key and credential.user is None"
    effect: allow
  - id: master_key_bypass
    at: backend/peekview/services/entry_service.py:997
    when: "credential.kind == MASTER_KEY"
    effect: allow

# ── 收敛点三要素：scope（L2/L3 用哪个动作；`forbidden` 仅阻断 OAuth） / tier（L4 用哪个档） / resource ──
endpoints:
  - {method: GET,    path: "/api/v1/entries/{slug}",                      scope: read,      tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/download",             scope: read,      tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/raw",                  scope: read,      tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/files/{file_id}",      scope: read,      tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/files/{file_id}/content", scope: read,   tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/files/{file_id}/render",  scope: read,   tier: read,   resource: Entry}
  - {method: PATCH,  path: "/api/v1/entries/{slug}",                      scope: write,     tier: write,  resource: Entry}
  - {method: DELETE, path: "/api/v1/entries/{slug}",                      scope: delete,    tier: delete, resource: Entry}
  - {method: POST,   path: "/api/v1/entries/{slug}/shares",               scope: share,     tier: share,  resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/shares",               scope: share,     tier: share,  resource: Entry}
  - {method: POST,   path: "/api/v1/entries/{slug}/shares/revoke",        scope: share,     tier: share,  resource: Entry}
  - {method: POST,   path: "/api/v1/entries/{slug}/star",                 scope: write,     tier: read,   resource: Entry}
  - {method: DELETE, path: "/api/v1/entries/{slug}/star",                 scope: write,     tier: read,   resource: Entry}
  - {method: GET,    path: "/api/v1/entries/{slug}/reads",                scope: read,      tier: read,   resource: EntryReadStats}
  - {method: GET,    path: "/api/v1/teams/{slug}",                        scope: read,      tier: read,   resource: Team}
  - {method: PATCH,  path: "/api/v1/teams/{slug}",                        scope: write,     tier: write,  resource: Team}
  - {method: DELETE, path: "/api/v1/teams/{slug}",                        scope: delete,    tier: delete, resource: Team}
  - {method: POST,   path: "/api/v1/teams/{slug}/members",                scope: write,     tier: write,  resource: Team}
  - {method: DELETE, path: "/api/v1/teams/{slug}/members/{user_id}",      scope: write,     tier: write,  resource: Team}
  - {method: POST,   path: "/api/v1/teams/{slug}/leave",                  scope: write,     tier: read,   resource: Team}
  - {method: DELETE, path: "/api/v1/apikeys/{key_id}",                    scope: forbidden, tier: delete, resource: ApiKey}
  - {method: POST,   path: "/api/v1/entries",                             scope: write,     tier: write,  resource: Container}
  - {method: POST,   path: "/api/v1/teams",                               scope: write,     tier: write,  resource: Container}
  - {method: GET,    path: "/api/v1/entries",                             scope: read,      tier: null,   resource: null}
  - {method: GET,    path: "/api/v1/teams",                               scope: read,      tier: null,   resource: null}
  - {method: GET,    path: "/api/v1/stars",                               scope: read,      tier: null,   resource: null}
  - {method: DELETE, path: "/api/v1/stars",                               scope: write,     tier: null,   resource: null}

# ── 非 decide() 端点总账（Z3：27 endpoints + 2 account + 15 forbidden_for_oauth + 14 public_or_redirect = 58）──
# 注：DELETE /api/v1/apikeys/{key_id} 已在 endpoints（scope: forbidden）并同受 forbidden_for_oauth 阻断，故既有 forbidden_for_oauth 总数 = 15 + 1 = 16
non_decide_endpoints:
  account:
    - {method: POST,   path: "/api/v1/auth/logout"}
    - {method: GET,    path: "/api/v1/auth/me"}
  forbidden_for_oauth:
    - {method: GET,    path: "/api/v1/apikeys"}
    - {method: POST,   path: "/api/v1/apikeys"}
    - {method: DELETE, path: "/api/v1/apikeys/expired"}
    - {method: POST,   path: "/api/v1/auth/change-password"}
    - {method: PATCH,  path: "/api/v1/auth/me"}
    - {method: DELETE, path: "/api/v1/auth/me"}
    - {method: GET,    path: "/api/v1/admin/stats"}
    - {method: POST,   path: "/api/v1/admin/cleanup"}
    - {method: GET,    path: "/api/v1/admin/users"}
    - {method: DELETE, path: "/api/v1/admin/users/{user_id}"}
    - {method: POST,   path: "/api/v1/admin/users/{user_id}/disable"}
    - {method: POST,   path: "/api/v1/admin/users/{user_id}/enable"}
    - {method: POST,   path: "/api/v1/admin/users/{user_id}/promote"}
    - {method: POST,   path: "/api/v1/admin/users/{user_id}/demote"}
    - {method: POST,   path: "/api/v1/admin/users/{user_id}/reset-password"}
  public_or_redirect:
    - {method: GET,    path: "/"}
    - {method: POST,   path: "/api/v1/auth/login"}
    - {method: POST,   path: "/api/v1/auth/register"}
    - {method: POST,   path: "/api/v1/captcha/challenge"}
    - {method: POST,   path: "/api/v1/captcha/redeem"}
    - {method: POST,   path: "/api/v1/captcha/siteverify"}
    - {method: GET,    path: "/api/v1/config/captcha"}
    - {method: GET,    path: "/api/v1/config/diagram"}
    - {method: GET,    path: "/api/v1/config/limits"}
    - {method: GET,    path: "/health"}
    - {method: GET,    path: "/llms.txt"}
    - {method: GET,    path: "/metrics"}
    - {method: GET,    path: "/{path}"}
    - {method: GET,    path: "/{slug}/raw"}

# ── OAuth 启用后新增的 3 个 admin client 管理端点（同受 require_admin 阻断 OAuth，不计入 58）──
oauth_added_forbidden_for_oauth:
  - {method: POST,   path: "/api/v1/admin/oauth/clients"}
  - {method: GET,    path: "/api/v1/admin/oauth/clients"}
  - {method: DELETE, path: "/api/v1/admin/oauth/clients/{client_id}"}
```
<!-- AUTHZ-SPEC-END -->

#### 2.16.2 三层求值（顺序固定，短路即最终结论）

```
allow = Authority.ok                                       # L3（唯一读 is_admin 处）
      ∧ CredentialLimit(credential, scope_action)          # L2（admin 无特例）
      ∧ L4(credential, authority, endpoint, resource)      # L4（内不出现 is_admin）

# ── L3：账户层能力门槛 —— 形参里没有 resource，输出授权域而非布尔 ──────────
UserPermission(credential, scope_action) -> Authority(ok, scope, user_id)
  user = credential.user
  user is None        => Authority(ok = scope_action in ANONYMOUS_ACTIONS, scope="NONE", user_id=None)
  not user.is_active  => Authority(ok = False,                            scope="NONE", user_id=user.id)
  scope_action not in USER_ACTIONS and scope_action != "forbidden"
                      => Authority(ok = False,                            scope="NONE", user_id=user.id)
  otherwise           => Authority(ok = True,
                                   scope = "ALL" if user.is_admin else "SELF",
                                   user_id = user.id)

  USER_ACTIONS      = set(actions.user)                      # ← 由 SPEC 派生，不手抄
  ANONYMOUS_ACTIONS = set(actions.anonymous_base) | {
                        a for a, cfg in actions.anonymous_config_augment.items()
                        if getattr(config.auth, cfg.split(".", 1)[1]) }
  # 实测：actions.anonymous_config_augment={write: auth.allow_anonymous_create}，后者默认 True
  #       ⇒ 匿名 POST /entries = 201（实测条目见 §2.16.9）；关闭该配置后匿名建 entry 变 401（L3→401）

# ── L2：凭证范围 —— 归一表见 §2 Q4 补充；None 与 frozenset() 严格区分 ──────
# 注：`forbidden` 为 Z1 禁授哨兵（不入 scope_set，保持 D4 的 4 类与 I-B 不变）
CredentialLimit(credential, scope_action):
  scope_action == "forbidden":
    credential is None                          => False
    credential.kind == OAUTH_ACCESS_TOKEN       => False  # Z1：OAuth 即使含全 scope 且属 admin 亦返 403
    credential.kind in (SESSION_JWT, MASTER_KEY) => True
    credential.kind == API_KEY                  => normalize_scopes(credential) == ALL_SCOPES  # 仅存量 NULL 全权 pv_ 放行
  credential is None                     => scope_action in ANONYMOUS_ACTIONS
  action_to_scope[scope_action] is None  => True       # account 类动作不需 scope
  normalize_scopes(credential) is None    => False      # I2 缺省拒绝
  else => required_scope(scope_action) subset-of normalize_scopes(credential)

# ── L4：资源规则 —— 形参无 is_admin，只消费 authority.scope ────────────────
L4(credential, authority, endpoint, resource):
  resource is None
      => True    # 无资源：L4 无输入，结论已由 L3 ∧ L2 给定（见 2.16.6）
  resource.status == archived and resource.kind == Entry
      => status_tier.Entry[endpoint.tier] 求值（含 anonymous_guard）
  otherwise
      => kind_tier[resource.kind][endpoint.tier] 求值，任一谓词成立即 True

  # 谓词求值：grant 项例外——它属于"凭证侧封闭键"，不是资源属性；其余全部是资源属性
```

**三处结构性不变量**（P3 用一条断言锁住，防 X1 同型复发）：

```
I-A  set(actions.user) == set(action_to_scope) | set(actions.account_only_no_scope)
I-B  set(action_to_scope.values()) - {None} == set(scope_set)   # 每个 scope 至少被一个动作使用，且无凭空 scope
I-C  actions.anonymous_base subset-of actions.user
```

> r2 的设计违反 I-A：`USER_ACTIONS` 手抄成 `{read, write, share, delete, account}`，与 `action_to_scope`
> 的键集少了 `download` ⇒ L3 把 download 判死，而 L4 的 read/download 档永远执行不到。
> 本轮把 `USER_ACTIONS` 改成**从 `action_to_scope` 派生**（`set(action_to_scope) | {account}`），
> 结构上不可能再漏——这是 X1 的根治，不是补一个成员。

#### 2.16.3 L4 档位表（**由 `kind_tier` / `status_tier` 渲染；验收脚本断言本表与 SPEC 逐格一致**）

**默认资源（`status=active|published`，`kind=Entry`）**：

| action | `is_public` | `owner` | `team_member` | `team_owner` | `admin_domain` | `grant` |
|---|---|---|---|---|---|---|
| `read` | 授予 | 授予 | 授予 | 授予 | 授予 | 授予 |
| `download` | 授予 | 授予 | 授予 | 授予 | 授予 | 授予 |
| `write` | 不授予 | 授予 | 不授予 | 不授予 | 授予 | 不授予 |
| `delete` | 不授予 | 授予 | 不授予 | 不授予 | 授予 | 不授予 |
| `share` | 不授予 | 授予 | 不授予 | 不授予 | 授予 | 不授予 |

**其它资源形状**（`kind_tier` 的其余行）：

| `resource.kind` | action | 授予谓词 |
|---|---|---|
| `Team` | `read` | `owner`, `team_member` |
| `Team` | `write` | `owner` |
| `Team` | `delete` | `owner` |
| `Team` | `share` | （无） |
| `ApiKey` | `read` | `owner` |
| `ApiKey` | `delete` | `owner`, `admin_domain` |
| `EntryReadStats` | `read` | `owner`, `admin_unconditional` |
| `Container` | `write` | `self_owned`, `team_member`, `team_owner`, `public_container` |

**`status=archived` 的 `Entry`**（覆盖上表首张）：

| action | `admin_unconditional` | `owner` | `live_star` | `is_public` | `team_member` | `team_owner` |
|---|---|---|---|---|---|---|
| `read` | 授予 | 授予 | 授予 | 不授予 | 不授予 | 不授予 |
| `download` | 授予 | 授予 | 授予 | 不授予 | 不授予 | 不授予 |
| `write` | 授予 | 授予 | 不授予 | 不授予 | 不授予 | 不授予 |
| `delete` | 授予 | 授予 | 不授予 | 不授予 | 不授予 | 不授予 |
| `share` | 授予（再撞业务前置 → 400） | 授予（同） | 不授予 | 不授予 | 不授予 | 不授予 |

> 三张表都是 `kind_tier` / `status_tier` 的**渲染结果**，不是第二份规则。验收脚本
> （`.agate-tmp/p2-arch-r3/verify_spec_derived.py` 的 CHECK-2）会解析这三张 markdown 表并逐格比对 SPEC，
> 任一侧改动而另一侧没跟上就 exit 1。

#### 2.16.4 `team_owner` 是独立谓词（r3 新增，我实测发现，上一版漏了）

`can_read_entry(entry, user_id, is_admin, is_team_member, is_team_owner=False)`（`entry_service.py:90`）
**同时收 `is_team_member` 与 `is_team_owner`** 两个形参，来源分别是
`team_membership.py:16 team_membership_exists` 与 `team_membership.py:33 team_owner_exists`。
即：**团队 owner 没有 `team_members` 行，但仍算 team 范围的读者**。

实测（`.agate-tmp/p2-arch-r3/probe_team_owner.py`，隔离实例；团队 owner=`towner`，成员=`member`，
entry owner=`eowner`，`team_members` 行实测只有 `[4]`=member，不含 towner）：

| 主体 | read | download | raw | write |
|---|---|---|---|---|
| `towner`（团队 owner，**无** membership 行） | **200** | **200** | **200** | 404 |
| `member`（成员，非 owner） | 200 | 200 | 200 | 404 |
| `eowner`（entry owner，非成员） | 200 | 200 | 200 | 200 |
| `other`（非成员非 owner） | 404 | 404 | 404 | 404 |
| `zadm`（admin，非成员） | 200（现状旁路） | 200 | 200 | 200 |

⇒ read/download 档必须**同时**含 `team_member` 与 `team_owner`。只写「team 成员」会让
「自建团队的 owner 读自己团队的 entry」返 404 —— 与 r2 漏 `download` 是同一类遗漏（漏一个谓词维度）。
同理 `POST /teams/{slug}/leave` 的 L4 档是 `read`（团队 owner 不能退，成员可退；实测 owner 400 / member 200）。

#### 2.16.5 资源形状映射与失败状态码（X3 修法）

**（a）三类资源 → 形状映射**

| 实体 | resource 键 | 有无 `team_id` 字段 | `admin_domain` 是否适用 | 实测依据 |
|---|---|---|---|---|
| `Entry` | `entry.id` | **有** | **适用** | 表四 48 格 |
| `Team` | `team.id` | **无**（`models.py:188-215` 只有 `slug`/`owner_id`/`name`；`predicate_defs.team_member` 对 `Team` 取 `resource.key` 即 `team.id`，确保成员 `GET /teams/{slug}` 仍 200，见 N10） | **不适用** | admin 对他人 team 的 `GET/PATCH/POST members/DELETE members/DELETE team` **5 项全 404**；非 owner 成员 `GET /teams/{slug}` **200** |
| `ApiKey` | `api_key.id` | **无**（同样视为 `None`） | **适用**（`None IS NULL` 恒真） | admin 撤销他人 key **200**；非 owner 非 admin **403** |
| `EntryReadStats` | `entry.id` | 有 | 不适用（用 `admin_unconditional`） | admin 读 team entry 的 reads **200** |
| `Container` | `(owner_id, team_id)` | 有（来自请求参数） | 不适用 | 见 2.16.6 |

**为什么 `Team` 必须显式排除 `admin_domain`**：`admin_domain` 的定义是
`authority.scope="ALL" ∧ resource.team_id IS NULL`。`Team` 模型没有 `team_id` 列，若把它当资源传入，
该条件**恒成立** ⇒ admin 凭空获得改/删他人 team 的能力。而现状 `team_service.py:217-219` 的
`_assert_owner` 只比 `team.owner_id != current_user_id`、**完全不看 `is_admin`**，
`api/teams.py:45-51` 的 `get_team` 也只传 `current_user.id` ⇒ team 域**从来没有 admin 旁路**。
⇒ `Team` 的档位表里不出现 `admin_domain`，与既有实现一致。

**（b）失败状态码映射（`deny_status`）**

| 资源域 | 拒绝状态码 | 依据 | 既有测试 |
|---|---|---|---|
| `Entry` | **404** | 防 slug 枚举（`entry_service.py:89-104` docstring 明写 N8） | `test_security.py` 一批 404 断言 |
| `Team` | **404** | 同上，`_assert_owner` 抛 `NotFoundError` | `test_team_validation.py` |
| `ApiKey` | **403** | `apikey_service.py:143` 抛 `ForbiddenError`；key 是**不可枚举的随机标识**（`pv_` + HMAC），无防枚举压力 | `test_apikey.py::test_cannot_revoke_others_key` 断言 403 |
| `EntryReadStats` | **404** | 与 Entry 同域（防"这个 entry 存在"） | `test_read_tracking.py::test_read_events_requires_owner_or_admin` 只断言 `in (403,404)` |
| `Container` | **422** | 既有契约：`entry_service.py:1277-1293` 的统一 `ParameterValidationError`（无存在性 oracle） | `test_team_validation.py::TestBdd21/22` 断言 422 |

> **为什么 ApiKey 是 403 而 entry/team 是 404（不是不一致，是刻意的）**：403/404 的取舍取决于
> **标识是否可枚举**。entry slug 与 team slug 是**用户可枚举的短标识**（slug 有 `SLUG_PATTERN`，
> 长度上限几十字符），返 403 等于确认"该 slug 存在"⇒ 必须 404。`ApiKey` 的 id 是自增整数但**没有
> 任何端点接受"他人 key id"作为枚举入口**（`GET /apikeys` 只返自己的，实测 3 个用户各只看到自己的 1 个），
> 且 `pv_` 值本身不可猜 ⇒ 无枚举面，保留 403 既符合既有语义、也不打红既有断言。
> **P4 不得把 api_key 的 403 改成 404**（`test_apikey.py:181` 硬断言 403）。

> **本表的执行方式（Z2 统一 `Decision` 与分层状态码映射）**：`decide()` 返回 **`Decision(allow: bool, failed_layer: Literal["L3", "L2", "L4"] | None, reason: str)`**（向后保留 `.allow` 属性；调用点统一经 `raise_for_decision(decision, resource.kind)` 映射 HTTP 状态码，禁止各自发明）：
> - `failed_layer == "L3"` → **401**（未认证 / `allow_anonymous_create=False` / 禁用用户 / 无效 `at_`，保住 `tests/test_apikey.py:356` 的 401 断言）
> - `failed_layer == "L2"` → **403**（OAuth scope 缺失或不足 / `scope: forbidden` 阻断 `OAUTH_ACCESS_TOKEN`，满足 P1 BDD-23 与 Z1）
> - `failed_layer == "L4"` → 按 `deny_status[resource.kind]` 映射（`Entry`/`Team`/`EntryReadStats` **404**、`ApiKey` **403**、`Container` **422**；保住 `tests/test_team_validation.py:71-116` 的 422 断言）。
> 注：对 `Entry` 的匿名可访问路由（`GET/PATCH /entries/{slug}`），默认 `allow_anonymous_create=True` 时 `write ∈ ANONYMOUS_ACTIONS`，匿名 `PATCH` 通过 L3/L2 并在 L4 失败 → 404（防枚举）；`DELETE /entries/{slug}` 在设 master key 时由中间件先返 401、未设时走 `:993` 早退。

#### 2.16.6 无资源路径 `resource is None`（X4 修法）

`decide()` 的契约有两种形态，**都必须实现**：

```
decide(credential, endpoint, resource) -> Decision(allow, failed_layer, reason)
  L3 fail              => Decision(False, "L3", reason)   # HTTP 401
  L2 fail              => Decision(False, "L2", reason)   # HTTP 403
  resource is None     => Decision(True,  None, "ok")     # L3 ∧ L2 通过且无 L4 输入
  L4 fail              => Decision(False, "L4", reason)   # HTTP deny_status[resource.kind]
  otherwise            => Decision(True,  None, "ok")
```

（由此同时保住 `Container` 三层失败状态码区分：`allow_anonymous_create=False` 匿名建 entry 在 L3 失败 → **401**，保住 `test_apikey.py:356`；OAuth 缺 `write` scope 在 L2 失败 → **403**，保住 BDD-23；无效/非成员 `team_id` 在 L4 失败 → **422**，保住 `test_team_validation.py:71-116`。）

**为什么这个形态不违反 I1/I2/I3**：`resource is None` 时 L4 **没有输入**（不存在可判的资源属性），
断言的是「账户门槛 ∧ 凭证范围」——这是 I1（交集）在"无资源维度"上的退化，不是并集放宽；
I2（缺省拒绝）完全保留（`normalize_scopes is None ⇒ False`）；I3（L4 不被 L2 短路）在无资源场景下
**无对象可短路**，故不适用而非被违反。

**哪些端点走 `resource is None`**（全部实测）：

| 端点 | 动作 | 现状 | 走 `resource is None` 的理由 |
|---|---|---|---|
| `GET /api/v1/entries` | read | 匿名 **200**（公开列表） | 无单一资源；逐行过滤复用同一谓词集 |
| `GET /api/v1/teams` | read | 匿名 **401** | 列表；`require_auth` 在 decide 之前拒 |
| `GET /api/v1/stars` | read | 匿名 **401** | 列表 |
| `DELETE /api/v1/stars` | write | 认证后合法体内 422 / 匿名 401 | 批量，逐条按 Entry 谓词过滤 |

**新建路径不用 `None`，而用 `Container` 资源**（这样 I1/I2 在"新建"上仍有效，而不是被绕开）：

```
Container(owner_id  = credential.user.id,          # 匿名创建时 owner_id = None，故 self_owned 不成立
          team_id    = 请求参数 team_id 解析出的 team.id（仅当请求未传或 team_id 为空串时为 None，表示个人容器；
                       若请求携带非空 team_id slug 但库中查无此团队，绝不得折叠为 None，须直接按 L4/Container
                       ParameterValidationError 返 422，或置为非 None 未解析哨兵令四谓词全 False → 422）,
          is_public  = 请求参数 is_public | 匿名强制 True)
kind_tier.Container.write = [self_owned, team_member, team_owner, public_container]
```

**⚠️ r3 补一条我实测出的强制规则（原版没有，属我推演漏项）**：匿名主体下 `self_owned` 不成立
（`user_id is None`），故 `Container.write` 的三个谓词**全部不成立** ⇒ 按模型应当**拒绝**。
但线上实测匿名建 entry 是 **201**（`auth.allow_anonymous_create` 默认 True）。二者的桥是：
**匿名创建一律强制 `is_public = True`**（`entry_service.py:265-267`：
`if current_user_id is None: is_public = True`），即匿名容器的归属由 `is_public` 这条**开放容器**规则授予，
`Container` 的档位表因此增补一个谓词：

```
kind_tier.Container.write = [self_owned, team_member, team_owner, public_container]
predicate_defs.public_container = "authority.user_id is None and container.is_public is True and container.team_id is None"
```

实测确认（`.agate-tmp/p2-arch-r3/probe9`）：匿名提交 `is_public=False` → **201 且实际 `is_public=True`、`owner_id=NULL`**；
把 `auth.allow_anonymous_create` 置 False → **401**。⇒ 与 `anonymous_config_augment` 联动闭合。
（若不给 `public_container`，则"匿名建 entry = 201"这条既有行为在模型里无来源，属**判据漏项**；
若给 `Container` 加 `admin_domain`，则"admin 往他人 team 建 entry = 422"会变 201，属**凭空越权**。
两个方向的错误都已避开。）

实测（`.agate-tmp/p2-arch-r3/probe_share_paths.py` 段 C）：

| 场景 | 实测 | `Container` 模型给出的结论 |
|---|---|---|
| 匿名建 entry（无 team） | **201** | `anonymous_config_augment` 放行 write ＋ `public_container` ✓（匿名强制 `is_public=True`） |
| 匿名建 entry（带 team） | **422** | write 允许、但 `team_id≠None` 且非 member ⇒ 无谓词成立 ⇒ deny ✓ |
| 成员（非 owner）建 team entry | **201** | `team_member` ✓ |
| 团队 owner（无 membership 行）建 team entry | **201** | `team_owner` ✓ |
| **admin 非成员**建 team entry | **422** | 无 `admin_domain` 项 ⇒ deny ✓（**这条是"admin 无特权"在新建路径上的判据**） |
| 普通用户建个人 entry | 201 | `self_owned` ✓ |

> **`admin_domain` 在 `Container` 上必须有、还是必须无？** 必须**无**。实测 admin 对**他人 team**
> 建 entry = **422**（被 `_resolve_team_for_user` 拒）。若给 `Container` 加 `admin_domain`，
> 这条会从 422 变 201 —— 又是一次"凭空给 admin 越权"，与 X3 的 Team 病灶同型。

**`api/entries.py:47 _share_cookie_allowed_for_user`（复审点名的"条件性判定"）**：该辅助函数在
**拿到 entry 之后**才被调用（`_check_share_cookie` 先查 `Entry` 再调它，`api/entries.py:64-91`），
故**可以构造完整 `Resource(kind=Entry, ...)` 传给 `decide()`**，不需要 `resource is None`。
它的语义对齐 `Entry` 的 `tier=read`：实测 `?share=<team entry token>` 的结果
admin **200** / member **200** / 非成员 **404** / 匿名 **200**（`probe_share_paths.py` 段 B）——
注意这里 admin 是 200 而 `admin_domain` 要求 `team_id IS NULL`，两者冲突，见下一段。

**⚠️ 一处必须显式登记的偏差（我实测发现，非复审点名）**：`_share_cookie_allowed_for_user`
现状对 admin 是**无条件放行**（`api/entries.py:50` `if entry.owner_id == current_user.id or current_user.is_admin: return True`），
不含 `team_id IS NULL` 限定。按 `admin_domain` 统一后，admin 走 share 通道读**非成员 team entry**
会由 200 变 404。这与 R4 登记的方向一致（admin 不得替代 team 规则），故**接受该变更**，但它
**不在表四的 48 格内**（表四没有 `?share=` 路径）⇒ 属新增行为变更，登记为 **R11**（见 §1.3），
P3 必须有一条红灯锁住，P7 逐条核对。

#### 2.16.7 `archived` 与 `expires_at`（X2 修法）

**（a）`expired` 不是 Entry 状态——已从形式化中删除**

实测 `models.py:31-36`：`EntryStatus` 只有 `ACTIVE` / `ARCHIVED` / `PUBLISHED`。
`backend/` 全仓 `grep -rn "PUBLISHED"` 只命中定义处与 `api/entries.py:178` 的合法值集合，
即 `published` 是**可写入但无专属分支**的状态（走 active 的可见性规则）。
`expired` 只存在于 `star_service` 的倒计时展示字符串与 `BaseBadge` 的显示变体，**不是 entry 状态**。

**（b）`expires_at` 过期在 read 路径不生效——实测**

`.agate-tmp/p2-arch-r3/probe_cleanjar.py` 段 D（隔离实例，`expires_at = now-3d`，`status=active`）：

| 路径 | owner | 非 owner | 该行 `status` |
|---|---|---|---|
| `GET /entries/{slug}` | **200** | 404 | `EntryStatus.ACTIVE` |
| `GET /entries/{slug}/download` | **200** | 404 | 同上 |
| `GET /entries/{slug}/raw` | **200** | 404 | 同上 |

⇒ `expires_at` **不是** L4 的 read/download 判据。它只作用于 **share 路径**：
`share_service.py:61-68`（建 share 时 `Cannot create share for expired entry` → **400**，实测
owner/admin 均 400）与 `entry_service.py:1375-1382`（`?share=` 读取时返回 None）。
⇒ `expires_at_policy: {read_paths: not_enforced, share_paths: enforced}`，写进 SPEC。

**（c）`archived` 的可见性是「状态 + 星标 + admin」，与 `is_public` 解耦**

`entry_service.py:419-431` 的 archived 分支是**独立的三段判断**（不是 `can_read_entry` 的前置）：
先 `not is_admin and current_user_id is None ⇒ 404`（BLOCKER-4 匿名守卫），再
`not is_admin and owner_id != current_user_id and not find_live_star(...) ⇒ 404`。

实测（`.agate-tmp/p2-arch-r3/probe_archived_precise.py`，四类 archived 资源 × 六类主体）：

| archived 资源 | admin | entry owner | **团队 owner** | team 成员 | 星标用户 | 非 owner 非星标 | 匿名 |
|---|---|---|---|---|---|---|---|
| 私有（owner=eowner） | 200 | 200 | 404 | 404 | **200** | 404 | 404 |
| 公开（owner=eowner，`is_public=true`） | 200 | 200 | 404 | 404 | **200** | 404 | 404 |
| team（owner=eowner，team owner=towner） | 200 | 200 | **404** | **404** | 404 | 404 | 404 |
| ownerless 私有（`owner_id=NULL`，star1 已星标） | 200 | **404** | 404 | 404 | **200** | 404 | 404 |

⇒ 三条关键结论（与上一版设计的 `status ∈ {archived} ⇒ False` 完全相反）：

1. **`is_public` 在 archived 下不授予任何东西**：公开 archived 对非 owner 非星标 = **404**（第 2 行倒数第 2 列）。
2. **team 成员 / 团队 owner 在 archived 下不授予任何东西**：team archived 对成员与团队 owner 都是 **404**。
   （这正是 `tests/test_team_visibility.py:285` 注释「team visibility not extended to archived」的语义。）
3. **owner 对 ownerless archived 是 404**（`owner_id != current_user_id` 对 `None` 恒真），
   唯一的非 admin 通道是**活星标** —— `tests/test_star_visibility.py::test_blocker4_ownerless_archived_anonymous_404` 的对应面。

据此写入 `status_tier.Entry`（见 2.16.3 第三张表）。**这套规则与既有实现逐字一致，不打红任何既有用例**：
`test_entry_lifecycle.py::test_owner_get_archived_entry_200` / `::test_admin_get_archived_entry_200` /
`::test_non_owner_get_archived_entry_404`、`test_star_visibility.py` 的 5 条、
`test_team_visibility.py::test_bdd_6_archived_team_entry_star_member_200`、
`test_archived_visibility.py` 的 13 条，实测 **60 passed / 0 failed**（命令见 §2.16.9）。

**（d）archived 的 delete / share 与 read 不同档**：实测 archived 的 `write`/`delete` 只由
`owner ∨ admin_unconditional` 决定（星标用户对 archived 的 write/delete 均 **404**，
`probe_gaps.py` 段 A），`share` 档通过后撞业务前置 → **400**（不是 403/404）。
⇒ 已写入 `status_tier.Entry` 与 `business_preconditions.share`。

#### 2.16.8 动作 → scope（`action_to_scope`，N5 的缺口在此闭合）

| action | `required_scope` | 依据 |
|---|---|---|
| `read` | `read` | Q13 的 11 项只读 API |
| **`download`** | **`read`** | 表四中 download 与 read **在 48 格内结论完全一致**（12 行 × 1 列逐格核对，见 §2.16.9）；且 OAuth 侧"下载"不需要比"读"更强的授权（下载内容 ≡ 读内容 + zip 包装） |
| `write` | `write` | Q13 的 10 项 |
| `share` | `share` | Q13 的 3 项（对外放大访问面，必须单列） |
| `delete` | `delete` | Q13 的 2 项（不可回滚） |
| `account` | **无 scope**（`null`） | `POST /auth/logout`、`GET /auth/me` 是账户自管，任何有效凭证天然拥有 |

> **为什么 `download` 归 `read` 而不单列**：表四里 download 与 read 的**每一格都同值**（我逐格核过），
> 且 MCP 的 `get_entry` 同时用 `/entries/{slug}` 与 `/raw`、下载是同源内容的另一种封装。
> 单列 `download` scope 会让 OAuth 的 scope 数从 4 涨到 5 而**不产生任何可观测的权限差异**——
> 违反 D4「不做先验细粒度」。若未来需要"可读不可下"，那是新增 scope 的产品决策，不在本任务。

#### 2.16.9 为什么必须按 action 分档（实测证据，r2 保留 + r3 补两项）

**（a）可见性谓词不授予处置权**（`.agate-tmp/p2-arch-r2/l4_action_dependence.py` + r3 复跑）：

| 资源 | 动作 | 非 owner 的 team 成员实测 | 结论 |
|---|---|---|---|
| team entry | **read** | **200** | 成员可读 |
| 同上 | **download** | **200** | 成员可下载（与 read 同档） |
| 同上 | **write**（PATCH） | **404** | 成员不能写 |
| 同上 | **delete** | **404** | 成员不能删 |
| 同上 | **share**（`POST /shares`） | **404**（r3 新增实测，补 N5b） | **成员不能建 share** |
| 公开 entry（owner=bob） | read / download | 200 / 200 | 公开可读可下 |
| 同上 | **write**（PATCH） | **404** | **`is_public` 只授予读/下载** |
| 同上 | **share** | 404 | `is_public` 不授予 share |
| owner 自己的 | write / delete / share | 200 / 200 / 201 | owner 列 ✓（排除"全拒"的假绿） |

**`share` 档的实测（补 N5b）**：`probe_share_paths.py` 段 A，6 类 entry × 5 类主体完整矩阵：

| entry | owner | admin | team 成员（非 owner） | 非成员 | 匿名 |
|---|---|---|---|---|---|
| 私有 | 201 | 201 | **404** | 404 | 401 |
| 公开 | 400（业务前置） | 400 | 404 | 404 | 401 |
| **team** | **201** | **201** | **404** | **404** | 401 |
| archived | 400 | 400 | 404 | 404 | 401 |
| expired | 400 | 400 | 404 | 404 | 401 |

⇒ `share` 档 = `owner ∨ admin_domain`，**不含 `team_member`**（实测 404，不再是推演）。
（admin 对 team entry 的 201 是**现状**的 L4 旁路，按 Q16 统一后变 404，见 R4。）

**（b）为什么这不是实现风格选择**：`is_public` 与"team 成员"表达**可见性**，
`write`/`delete`/`share` 表达**处置权**。把可见性当处置权的充分条件等于"看得到就能改"，
而实测证明全仓都不这么做（非 owner 写他人公开 entry = 404 是决定性证据）。

#### 2.16.10 验收证据（r3：脚本从设计文档派生，不再各写一份）

**机制**（本节的核心，回应 dispatch「本轮的核心要求」）：`<AUTHZ-SPEC>` 块是**唯一形式化来源**，
验收脚本 `.agate-tmp/p2-arch-r3/verify_spec_derived.py` **解析文档**得到常量与档位，再跑场景：

| CHECK | 断言 | 失败含义 |
|---|---|---|
| CHECK-1 | `<AUTHZ-SPEC>` 能被 `yaml.safe_load` 且必需键齐全 | 文档结构坏了 |
| CHECK-2 | §2.16.3 的**三张 markdown 表**与 SPEC 逐格一致 | 有人只改表没改 SPEC，或反之 |
| CHECK-3 | I-A / I-B / I-C 三条结构不变量 | X1 同型复发（动作词表与 scope 表漂移） |
| CHECK-4 | **P1 表四 48 格**：用 SPEC 跑出的结论 vs **从 `P1-requirements.md` 解析出的表四** | 设计与基线不符 |
| CHECK-5 | `deny_status` 与各域既有的状态码断言一致（404/404/403/422） | X3 同型复发（状态码自选） |
| CHECK-6 | `resource_none` 端点集与 `endpoints` 表中 `resource: null` 的条目一致 | X4 漏端点 |
| CHECK-7 | SPEC 内 `entry_status_members` **不含 `expired`**；`expires_at_policy.read_paths=not_enforced` | X2 复发 |
| CHECK-8 | 每类资源的 `kind_tier` 不含不适用的谓词（`Team`/`Container` 无 `admin_domain`、`ApiKey` 有） | X3 复发（admin 凭空越权） |
| CHECK-9 | `download` 与 `read` 的档位谓词集**完全相同**，且 P1 表四 12 行里 read≠download 的行数 = 0 | §2.16.8「download 归 read」的归属论证失效（将来若真出现 read≠download，此检查逼我们重新裁决） |
| **CHECK-10** | 导入 `create_app().openapi()`，机械验证 `<AUTHZ-SPEC>` 中 `endpoints`（27）与 `non_decide_endpoints`（`account` 2 + `forbidden_for_oauth` 15 + `public_or_redirect` 14 = 31）全部真实存在于 `openapi()["paths"]`（0 幻觉路径），各桶互不相交且并集 **100% 覆盖全部 58 条 OpenAPI 操作**；同时校验 `DELETE /api/v1/apikeys/{key_id}` 为 `scope: forbidden` 且 `"forbidden" not in scope_set` | Z1/Z3 复发（路径幻觉 / 漏端点 / 禁授端点误赋可授予 scope） |
| **CHECK-11** | 用 `<AUTHZ-SPEC>` 对 `Container` 四场景直接求值（已登录非成员/admin 传他人 `team_id != None` → False/422；已登录传未知 `team_id` 不折叠为 `None` → False/422；已登录个人 `team_id=None` → True/201；匿名传 `team_id != None` → False/422） | Z4 复发（`self_owned` 漏 `team_id is None` 导致跨 team 注入） |

**实测结果（r3 / r4 / r5）**：

| 验证 | 命令 | 结果 |
|---|---|---|
| 48 格 + 58 端点总账 + Container 四场景全量 | `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_spec_derived.py` | **CHECK-1..11 全 PASS（12/12）；48 格差异 0 格；58 条 OpenAPI 操作 0 幻觉 0 遗漏；Container 4/4 PASS** |
| archived 五类主体 | `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_archived_live.py` | 4 类 archived 资源 × 7 类主体 = **28 格全部与本文 §2.16.7 表一致** |
| archived 回归 | `cd backend && .venv/bin/python -m pytest tests/test_archived_visibility.py tests/test_star_visibility.py tests/test_entry_lifecycle.py tests/test_team_visibility.py --tb=no -p no:warnings -q` | **60 passed / 0 failed** |

**`archived` 五类主体（验收门槛 3）实测汇总**（`verify_archived_live.py` 输出，与 §2.16.7 表逐格一致）：

| 主体 | 私有 archived | team archived | ownerless 私有 archived（星标） |
|---|---|---|---|
| owner | **200** | **200** | 404（ownerless） |
| admin | **200** | **200** | **200** |
| 星标用户 | 200 | 404 | **200** |
| 非 owner 非星标 | 404 | 404 | 404 |
| 匿名（干净 cookie jar） | **404** | 404 | 404 |

#### 为什么 admin 仍是「L3 因子」而不是「L4 旁路」（r2 论证保留，形式化指针上移）

> **r3 起，L4 的档位表与"按 action 分档"的完整形态统一由 §2.16.1 的 `<AUTHZ-SPEC>` 与
> §2.16.3 的三张渲染表给出，本节不再重复档位表**（避免第二份副本 —— 这正是 r2 出错的根因）。

方向未变：L4 的形参里**没有 `is_admin`**，它只看 `authority.scope`——一个由 L3 计算出的抽象授权域。
判定「admin 特殊」只发生在 **L3**；L4 对 `scope=ALL` 与 `scope=SELF` 一视同仁地走同一条谓词。
⇒ `grep -c is_admin backend/peekview/security/resource_policy.py` 应为 **0**（§6 完成标志 12）。

**依据（P0 4.3 的三项枚举，未变）**：`is_admin` = 账户级能力 ⇒ ①；`is_team_member` / `team_owner` /
`owner` / `is_public` = 资源自身访问规则 ⇒ ③。二者不在同一因子 ⇒ admin 无法替代 team 规则 ⇒ I3 成立。

**实测确认现状是"L4 旁路"**（不是推测；r2 实跑保留，变量名 `carol`=admin 且**非** t1 成员，目标 = bob 的 team entry）：

| 操作 | 现状 | 新模型（按 SPEC 求值） |
|---|---|---|
| `GET /entries/team-e` | **200** | **404**（`admin_domain` 要求 `team_id IS NULL`） |
| `GET /entries/team-e/download` | **200** | 404 |
| `PATCH /entries/team-e` | **200** | 404 |
| `POST /entries/team-e/shares` | **201** | 404 |
| `DELETE /entries/team-e` | **200 且 owner 复读 404（真删）** | 404 |
| `can_read_entry(private+team_id=9, user_id=2 非成员, is_admin=True)` | **True**（函数级，team 关系根本未被查询） | **False** |

**保留的 admin 语义（不破坏既有产品行为）**：admin 读**任意私有 entry**（`team_id IS NULL`）仍 **200**
——由 L3 给出 `scope="ALL"`，`admin_domain` 项成立。这与 19 个测试里 `is_admin = True` 的既有设定一致。

**⚠️ 有意的行为变更**：admin 对**非自己团队的 team entry** 失去全部权限。这会翻转
`tests/test_share_team.py:74-99`（P1 的 BDD-11 断言 admin 可为非自己 team entry 建 share = 201）。
**这是 BDD-32 直接要求的结果**（"是管理员与有 read scope 两者相加不得替代资源规则"），不是设计便利。
缓解见 R4；**r3 新增的同源变更见 R11**（`?share=` 通道对 admin 的 200 → 404）。

#### Q16 修订记录（r2 → r3）

**r3 一轮的修订（回应 X1–X4 / N5 / N5b）**：

| 项 | r2（md5 `f68a7b42`） | r3（本轮） |
|---|---|---|
| 形式化来源 | 段落式伪码 + 手抄常量；验收脚本另写一份 | **单一来源**：§2.16.1 的 `<AUTHZ-SPEC>` YAML 块；三张 markdown 表是它的**渲染**，验收脚本解析它 |
| `USER_ACTIONS` | `{read, write, share, delete, account}` —— **漏 `download`** ⇒ download 全拒（X1） | 由 `set(action_to_scope) ∪ {account}` **派生**（`set(actions.user)`），结构上不可能漏；I-A 断言锁死 |
| `ANONYMOUS_ACTIONS` | `{read}` —— 匿名下载公开 entry 变 404（X1） | `set(actions.anonymous_base)` = `{read, download}` ⊕ `anonymous_config_augment` |
| `required_scope` / `ACTION_TO_SCOPE` | **全文未定义**（N5，X1 的根因） | `action_to_scope` 六行表（`download → read`，§2.16.8 有归属论证） |
| L4 read/download 档的谓词 | 缺 `team_owner`（我 r2 漏的维度） | `team_owner` 独立成谓词（§2.16.4 实测：团队 owner 无 membership 行仍 200） |
| L4 第一条判定 | `resource.status ∈ {archived, expired} ⇒ False`（X2：`expired` 是凭空枚举、archived 会打死 13+ 用例） | 删除 `expired`；archived 按 `status_tier` 分档，与 `entry_service.py:419-431` **逐字一致**（§2.16.7 四类资源 × 七主体实测） |
| 资源形状 | 只有 `Entry` 形状；Team/ApiKey 未映射（X3：admin 凭空获得改删他人 team） | `kind_tier` 覆盖 `Entry`/`Team`/`ApiKey`/`EntryReadStats`/`Container` 五类；`Team` 与 `Container` **不含 `admin_domain`**（CHECK-8） |
| 失败状态码 | `decide()` 只返 bool，状态码未定义（X3） | `deny_status` 表：Entry/Team/ReadStats **404**、ApiKey **403**、Container **422**，各带依据与既有测试名（§2.16.5） |
| 无资源路径 | `grep "resource is None"` = 0（X4） | `resource is None ⇒ allow = Authority.ok ∧ CredentialLimit`；4 个列表类端点走它，**新建走 `Container` 而非 None**（§2.16.6） |
| `share` 档依据 | 推演（N5b） | 实测：team 成员非 owner 对 team entry `POST /shares` = **404**（6 类 entry × 5 主体矩阵，§2.16.9） |

**r2 的修订（回应上轮 B2，保留作历史）**：

| 项 | 修订前（md5 `aacb42be`） | r2 修订后 |
|---|---|---|
| L3 形式化 | **【已废弃，勿实现】** 旧式把 `is_admin` 当 `ok` 的唯一来源（原 §2 Q16:538） | 见上方四分支 `Authority(ok, scope, user_id)` 式（**唯一有效形式化**） |
| `is_admin` 的角色 | `ok` 的**唯一**来源（⇒ 非 admin 的 `ok` 恒 False） | 只决定 `scope ∈ {ALL, SELF}`；`ok` 只看 `is_active` |
| 匿名分支 | 在 L3，**不含任何资源属性** ⇒ 匿名对私有资源也放行 | 移出 L3 的布尔：L3 只给 `ANONYMOUS_ACTIONS`；「匿名能读什么」交 L4 的 `is_public` |
| L4 形式化 | `team_id IS NULL ∨ user∈team ∨ owner==user ∨ is_public`（`team_id IS NULL` 项对**所有人**短路 ⇒ 任意登录用户可读他人私有） | 把该短路项限定为 `(authority.scope="ALL" ∧ team_id IS NULL)` |
| L3 定义处数量 | **2 处**（§1.1:79 与 Q16:538，互不等价）⇒ 违 BDD-3 | **1 处**（Q16；§1.1 只留函数签名 + 指针） |

#### 验收证据（r3 起：以下 24 条是 **r2 的历史记录，不是本轮权威判据**）

> ⚠️ **本轮（r3）的权威验收是 §2.16.10 的 `verify_spec_derived.py`**（从 `<AUTHZ-SPEC>` 派生，
> 9 项 CHECK 全 PASS、48 格差异 0）＋ `verify_archived_live.py`（28 格差异 0）。
> **下表保留是因为它记录了两个仍有价值的发现**（S22 的 `is_public` 不授予写、S23/S24 的成员删拒/下载放行），
> 但它所依据的脚本 `b2_l3_scenarios.py` **与 r2 设计文档不是同一份形式化**（脚本比文档多写了 `download`）
> —— 这正是 X1 的成因，**不要再用它作为验收依据**。

- 历史脚本：`.agate-tmp/p2-arch-r2/b2_l3_scenarios.py`（r2 时 exit 0；按 r2 文档原文改回则 S24 变红）
- r3 的对应验证：`.agate-tmp/p2-arch-r3/verify_spec_derived.py`（**解析文档**，非手写常量）
- r3 结果：**P1 表四 48 格差异 0 格；9/9 CHECK PASS**

| # | 场景 | 期望 | 实测 | 判定 |
|---|---|---|---|---|
| S1 | BDD-2 表四：owner 有效 JWT 读**自己私有** | True | True | ✓ |
| S2 | BDD-2 表四：owner 有效 JWT 读**自己公开** | True | True | ✓ |
| S3 | BDD-2 必含子判据：无凭证读**公开** | True | True | ✓ |
| S4 | BDD-2 必含子判据：无凭证读**私有** | False | False | ✓ |
| S5 | BDD-13：普通用户登录后 `/auth/me` | True | True | ✓ |
| S6 | Q16:564：admin 读**任意私有**（`team_id IS NULL`） | True | True | ✓ |
| S7 | publish：owner 写**自己** entry | True | True | ✓ |
| S8 | Q16/I3/BDD-32：admin 读**非成员 team** entry → 拒 | False | False | ✓ |
| S9 | Q4/BDD-38：存量 `pv_`（`scopes` 列 NULL=全权）读私有 | True | True | ✓ |
| S10 | I2/BDD-23：OAuth token `scopes=None` 读私有 → 拒 | False | False | ✓ |
| S11 | Q14/BDD-31：`SHARE_TOKEN` 读其封闭的私有 entry | True | True | ✓ |
| S12 | 防回归：**普通用户**读他人私有（`team_id NULL`）→ 拒 | False | False | ✓ |
| S13 | BDD-14：被禁用用户的有效 JWT 读自己私有 → 拒 | False | False | ✓ |
| S14 | BDD-2：匿名写公开 entry → 拒 | False | False | ✓ |
| S15 | I1/BDD-30：OAuth token 只有 `read` 却写自己 entry → 拒 | False | False | ✓ |
| S16 | BDD-23：OAuth token **显式空** scope 集读公开 → 拒 | False | False | ✓ |
| S17 | BDD-2 表四：team entry 成员 A 读 → 200 | True | True | ✓ |
| S18 | team entry 成员 A 写 → **实测 404**（P1 表四写 200，冲突见 §7.5） | False | False | ✓（按实测立期望） |
| S19 | BDD-2 表四：team entry **非成员**普通用户（非 owner）读 → 404 | False | False | ✓ |
| S20 | BDD-2 表四：team entry 无凭证读 → 404 | False | False | ✓ |
| S21 | Q16 保留语义：admin 写任意私有（`team_id NULL`）→ 200 | True | True | ✓ |
| S22 | **非 owner 写他人公开 entry → 拒**（`is_public` 不授予写；实测 404） | False | False | ✓ |
| S23 | team 成员**删** team entry → 拒（team 成员不授予删；实测 404） | False | False | ✓ |
| S24 | team 成员**下载** team entry → 放行（download 与 read 同档；实测 200） | True | True | ✓ |

#### 24 个场景的可复现清单与分类（**r2 历史记录**，r3 权威清单见 §2.16.10）

**历史复现命令**：`backend/.venv/bin/python .agate-tmp/p2-arch-r2/b2_l3_scenarios.py`（r2 口径，**已不作为判据**）。

| 类别 | 场景 | 数 | 说明 |
|---|---|---|---|
| **A. P1 硬性判据** | S1–S7 | **7** | 主 Agent 点名的 7 个 P1 硬性场景 |
| **B. 单项判据的补充正/反例** | S8–S11 | **4** | S8=I3/BDD-32；S9=Q4/BDD-38；S10=I2/BDD-23；S11=Q14/BDD-31 |
| **C. 防回归（修 B2 时最易引入的新漏洞）** | S12–S13 | **2** | S12=普通用户读他人私有 → 拒（评审建议公式会挂的两条之一）；S13=BDD-14 |
| **D. 动作类别 × 匿名/scope 交叉** | S14–S16 | **3** | S14=匿名写公开；S15=I1/BDD-30；S16=BDD-23 显式空集 |
| **E. BDD-2 表四 team 资源行** | S17–S20 | **4** | S17=成员读 200；**S18=成员写（按实测 404，见 §7.5）**；S19=非成员读拒；S20=匿名读拒 |
| **F. Q16 保留语义的第二个动作** | S21 | **1** | admin **写**任意私有（S6 只测 read） |
| **G. L4 action 分档（r2 追加，实测驱动）** | S22–S24 | **3** | S22=非 owner 写公开 entry 拒；S23=team 成员删拒；S24=team 成员下载放行 |
| **合计** | | **24** | **24/24 符合，exit 0** |

**与主 Agent 独立验证的 14 个场景的关系（如实说明，不撑大数字）**：
- 主 Agent 的 14 个**全部落在 A/B/C/F 类里**（含 BDD-2 四个必含子判据、BDD-13、I3、I2 的 `None`/`∅` 双拒、S12）⇒ **结论一致，互为独立复现**。
- **我多出的 10 个里，判据性最强的 6 条（建议补验）**：
  - **S9**（存量 `pv_` NULL 全权 → 放行）：B1 的判据在 `decide()` 层的端到端验证——"改 B1 有没有把存量 key 改挂"的唯一直接证据。
  - **S11**（`SHARE_TOKEN` 读封闭资源 → 放行）：验证 share 通道没被 L2 的 scope 校验误伤（Q14 的要点就是"share 的 `{"read"}` 不该被 I2 拒"）。
  - **S15**（只有 `read` 却 `write` → 拒）：**只测"scope 缺失被拒"不足以证明 I1**，必须有"有 scope 但不够"的样本，否则无法区分"实现了 scope 校验"与"只要非空就放行"。
  - **S21**（admin **写**任意私有 → 放行）：`is_admin` 的授权域改造若只对 read 生效，S6/S8 会全绿而 S21 才暴露写路径。
  - **S22**（非 owner 写他人公开 entry → 拒）：**`is_public` 不授予写**——这条是我本轮发现 L4 必须按 action 分档的直接证据之一（实测 404）。
  - **S23 / S24**（team 成员删拒 / 下载放行）：验证 download 与 read 同档、且 team 成员**不**获得删权限。
- **坦白说，24 里有 2 条区分度不高**：**S2**（owner 读自己公开）与 S1 在判定路径上都命中 `is_public` 或 `owner` 项，主要贡献是 P1 表四的形式对称性；**S14**（匿名写公开）与 S4 同属"匿名 + 非匿名动作"分支。保留是因为 P1 表四逐格列了、成本为零，但不应据此夸大覆盖度。
- **口径（可复算）**：**判据性场景 = 22**（24 − S2 − S14）；若再扣除主 Agent 已独立覆盖、判定路径完全相同的 S17/S20，**「净新增覆盖」= 20**。两个数都能从脚本输出逐条核出来。

**为什么不是照抄评审给的公式（诚实登记，供复审对照）**：eng-review §4 B2 给出的修法是 `UserPermission = user≠None ∧ is_active ∨ (anonymous ∧ …)`，只改 L3、不动 L4。我实测该组合（`.agate-tmp/p2-arch-r2/b2_review_formula_check.py`）：**S4（匿名读私有）与 S12（普通用户读他人私有）两场景不符期望**——根因是 L4 的 `team_id IS NULL` 项对所有人短路、而 L3 已不再区分 admin。故本轮修法 = 评审的 L3 方向 + 把 `is_admin` 的语义落到 L3 输出的授权域、由 L4 的 `(scope="ALL" ∧ team_id IS NULL)` 承接。**admin 定位方向未变**（仍是 L3 因子、L4 无形参），符合 dispatch「不得推翻」第 2 条。

**落点**：`access_decision.py` + `user_permission.py` + `resource_policy.py`；`tests/test_tpv0107_access_decision.py` 必须覆盖上表 **6 行 Q16 现状对比表 + 上表 21 行**（P3 红灯集应至少含 S1/S4/S5/S6/S7/S8/S12 七条）；BDD-32。

---

## 3. `gate_commands`（P2 固化，P4–P6 不得修改）

见**文件末尾** `gate_commands:` 多行块（由 `agate-md-field-set-gate-commands.py` 写入，非手写——工具逐 key 校验 `is_legal_gate_key` 后才落盘）。

设计说明：
- 全部 key **引用 Makefile target**（项目 `project.md:29` 硬要求），不手写裸 `pytest`/`npx`
- 4 个域按**独立 key** 声明，不用 `&&` 拼接（短路会掩盖后半段：`--strict` 反模式）
- UI 受影响为真 ⇒ **`P5_e2e` 必填**，且用 `E2E_SPEC=` 只跑本任务新增 spec（45 个既有 spec 全量会超 600s）
- **架构适应度检查**：`P5` 内含 `tests/test_tpv0107_fitness.py`（AST/grep 断言：`auth.py` 无 AS 代码、L4 只出自 `decide()`、判别函数全局唯一），满足"该维度存在"
- `P3` 只声明裸 key（禁 `P3_xxx`）；`P3` 不配 `_timeout_seconds`（走 `AGATE_TDD_TIMEOUT`）
- 耗时档位：单元 120s / E2E 900s（高于内层 600s 硬超时，留余量）/ 类型检查 120s

## 4. `files_to_read`（P4 implementer 的上下文地图）

> 只列**实现确实需要参考**的，大文件标行号。按批归属标注（`[b1]`~`[b14]`，与 §8 批次表一致）。

- `backend/peekview/auth.py:112-217` `[b1]` — JWT create/decode、`get_current_user` 四级优先级、`require_auth`/`require_admin` 语义分离（`require_admin` 内调 `ensure_first_party_credential` 阻断 OAuth，且 `auth.py` 不引入 `oauth` 字样）
- `backend/peekview/api/_shared.py:85-118` `[b1]` — `_looks_like_jwt`（要删）/ `_is_global_api_key_auth`（保留签名改内部）
- `backend/peekview/services/apikey_service.py:140-150, 167-210` `[b1]` — `verify_api_key` 返回 `(User, ApiKey)`（L2 信息被调用方 `auth.py:184` 丢弃）
- `backend/tests/test_t082_dedup.py:30-50` `[b1]` — "判别函数全局唯一"断言（扩展点）
- `backend/peekview/services/share_service.py:188-260` `[b2]` — `verify_share_token`/`verify_share_cookie`（Grant adapter 的属性来源 + `view_count+1` 有状态副作用）
- `backend/peekview/models.py:369-404` `[b2]` — `EntryShare` 列定义（adapter 属性映射的唯一依据，**不改表**）
- `backend/peekview/services/entry_service.py:89-104, 978-1030` `[b4]` — `can_read_entry`（L4 首行早退）+ `delete_entry`（`allow_local` 早退，**不改**）
- `backend/peekview/api/entries.py:35-55, 200-270, 385-400, 458-490` `[b4]` — 辅助 L4 函数 / `?share=` 分支的复合判断 / reads 端点 / `delete` 路由的 `allow_local` 计算
- `backend/tests/test_share_team.py:68-100` `[b4]` — admin team 语义断言（Q16 会使其变红，须同批更新）
- `backend/peekview/api/files.py:460-530` `[b5]` — `resolve_entry_raw` 的**直接调用** `get_current_user`（P1 点名最易漏）+ 复合 L4 条件块
- `backend/peekview/services/share_service.py:40-60, 120-175` `[b5]` — `create_share` 的三处 `if not is_admin and owner != user`（L4 落点）
- `backend/peekview/services/team_service.py:80-95` `[b6]` — 复合 L4 判（admin/owner/member 三合）
- `backend/peekview/services/apikey_service.py:143` `[b6]` — `if not is_admin and api_key.user_id != user_id`（`scope: forbidden, tier: delete, resource: ApiKey`）
- `backend/peekview/api/apikeys.py:1-79` `[b6]` — 4 处 `Depends(require_auth)` → `Depends(require_non_oauth_auth)`（Z1 阻断 OAuth）
- `backend/peekview/api/auth.py:191-271` `[b10]` — `GET /me` 保持 `Depends(require_auth)`，`PATCH/DELETE /me` 与 `POST /change-password` 改为 `Depends(require_non_oauth_auth)`（Z1 阻断 OAuth）
- `packages/mcp-server/node_modules/@modelcontextprotocol/sdk/dist/esm/client/auth.d.ts:15-60, 210-230` `[b7]` — `OAuthClientProvider` 接口 + `auth()` / `selectResourceURL()`（**只读参照接口形状**，b7 在 Python 侧）
- `backend/peekview/config.py:105-200, 278-350, 380-460` `[b9]` — `PeekStorage`/`PeekServer.api_key`/`PeekAuth`/`PeekConfig.__init__`；注意 `:436-440` 的 debug captcha 坑（设任一 `PEEKVIEW_AUTH__*` 会跳过关闭）
- `backend/peekview/database.py` `[b9]` — `_run_migrations` 幂等模式（三表 `CREATE TABLE IF NOT EXISTS` + `ApiKey.scopes` 先查 `PRAGMA table_info` 再 `ADD COLUMN`）
- `backend/peekview/models.py:266-308, 1186-1225` `[b9]` — `ApiKey`（加 `scopes` 可空列）/ share 请求响应 schema 的 `UtcSerializeMixin` 惯例
- `backend/peekview/main.py:25-72` `[b10]` — `FRONTEND_ROUTES` / `_prefers_json` / `_is_frontend_route`（BDD-43 落点）
- `backend/peekview/main.py:314-386` `[b10]` — `api_key_auth` 中间件放行面（加 `.well-known`）+ **`:345`/`:351` 两行 `pv_` 字面量（必须同批同改）**
- `backend/peekview/main.py:430-445, 530-565` `[b10]` — 10 个 router include 顺序 + 两个 catch-all 的注册点（`.well-known` 必须在 `_setup_static_files` 之前）
- `backend/tests/conftest.py:1-60` `[all]` — `isolate_config_file` autouse 隔离（新测试必须沿用，不得自带 tmpdir 逻辑）
- `packages/mcp-server/src/server.ts:95-135, 180-200` `[b11]` — `authenticate` 只认 `pv_` / `auth.userToken` 进 session
- `packages/mcp-server/src/client.ts:30-60, 130-150, 215-230` `[b11]` — 两处原样转发 + `fetchEntryRaw` 无凭证出站（**不改**，登记入威胁面）
- `frontend-v3/src/router.ts` `[b12]` — 新路由注册（`/oauth/authorize` 必须在 `/:slug` 之前）
- `frontend-v3/src/components/LoginDialog.vue` `[b12]` — 既有的表单/校验/错误提示交互参照（确认页的同意/拒绝按钮与 toast 用法）
- `frontend-v3/src/views/SettingsView.vue:1-95` `[b13]` — `validTabs` + desktop/mobile 双套渲染 + `data-testid` 约定
- `frontend-v3/src/components/settings/ApiKeySettingsTab.vue` `[b13]` — 新 tab 的组件结构/样式参照（`data-testid="apikeys-content"`）
- `frontend-v3/src/components/ConfirmDialog.vue` `[b13]` — **要改**：加 `@keydown.escape` + `tabindex="-1"`（见 UI 设计「可访问性事实修正」）；同时是 8 个消费点的共享组件，改动后须跑 `make test-frontend`
- `frontend-v3/src/components/EmptyState.vue` / `TimeDisplay.vue` / `useRelativeTime.ts` `[b13]` — 空态与时间显示的既有标准件（`DESIGN.md:309-311` 的日期分档规则已由 TimeDisplay 实现）
- `backend/peekview/api/admin.py:22-115` `[b8]` — 既有 admin 路由的 `require_admin` 依赖与响应模型惯例（新增 `/api/v1/admin/oauth/clients` 仿此写）
- `scripts/seed-debug.py:156-300` `[b14]` — `main()` 的 HTTP 驱动结构 + `register()`/幂等风格（新增"造 OAuth client"段的落点；**alice 是首个注册用户 ⇒ is_admin=True**，`api/auth.py:58`）
- `DESIGN.md:150-270, 280-295` `[b12]` `[b13]` — 组件规则（BaseButton 四变体/ConfirmDialog alertdialog）/ Tabs / 断点 640-1024 / touch 44px（`:270`）/ 对比度 4.5:1（`:289`）
- `frontend-v3/playwright.config.ts` + `scripts/run-e2e-tests.sh:70-100` `[b14]` — `E2E_SPEC` 单 spec + `E2E_TIMEOUT`（默认 600s）+ 刻意无 `webServer`
- `scripts/probe-runtime-baseline.py:460-520` `[b14]` — 48 格矩阵探针的 team-entry 构造（P1-review WARNING-新3：owner 与 BDD-2 Given 不符，数值不受影响；**期望值无需重钉**——delete 列的 3 格旁路行为在本次不收敛，见 §7.1）

### 4.3 UI 稳定测试标识清单（P3 test-designer 用，不用 class 名）

> ⚠️ **作用域列是必需项（r2 新增，回应 design-review L-3 / W-7）**：`SettingsView.vue` 的 desktop 与 mobile 是**两棵同时存在于 DOM 的子树**（`display:none` 隐藏，非 `v-if`）⇒ 同名 testid 会出现 **2 个**，`page.locator()` 命中 2 个会触发 Playwright strict mode 报错。E2E **必须**带作用域前缀定位，范式见 `frontend-v3/e2e/admin.spec.ts:82-83` / `:276`。

| 元素 | `data-testid` | **作用域** | E2E 定位式 |
|---|---|---|---|
| 已授权应用 tab（desktop） | `tab-authorized-apps` | `.desktop-only` | `.desktop-only [data-testid="tab-authorized-apps"]` |
| 移动端分区标题 | `mobile-section-authorized-apps` | `.mobile-only`（`.mobile-stacked`） | `.mobile-stacked [data-testid="mobile-section-authorized-apps"]` |
| 已授权应用容器 | `authorized-apps-content` | **两棵都有** ⇒ **必须带作用域** | `.desktop-only [data-testid="authorized-apps-content"]` 或 `.mobile-only [...]` |
| 单条授权记录 | `authorized-app-{grant_id}` | 继承容器的两棵 | 同上前缀 + ` [data-testid="authorized-app-{id}"]` |
| 记录内字段 | `authorized-app-{grant_id}-name` / `-scope` / `-created` | 同上 | 同上 |
| 撤销按钮 | `revoke-grant-{grant_id}` | 同上 | 同上 |
| 空态 | `authorized-apps-empty` | 同上 | 同上 |
| 列表加载失败重试（**r2 新增**） | `authorized-apps-retry` | 同上 | 同上 |
| 授权确认页根 | `oauth-consent-page` | **单棵**（独立顶层页，非 Settings 双套） | `[data-testid="oauth-consent-page"]`（无前缀） |
| 确认页状态锚点（**r2 新增**） | 根上的 `data-consent-state` 属性 | 单棵 | `await expect(root).toHaveAttribute('data-consent-state','<x>')`，`<x>` ∈ `loading`/`ready`/`unauthenticated`/`invalid-client`/`scope-forbidden`/`already-granted`/`load-failed`/`submitting`/`approved`/`denied` |
| 同意 / 拒绝按钮 | `oauth-consent-approve` / `oauth-consent-deny` | 单棵 | `[data-testid="oauth-consent-approve"]` |
| 应用标识 / 范围文本 | `oauth-consent-client-name` / `oauth-consent-scopes` | 单棵 | 同上 |
| 未登录态「去登录」（**r2 新增**） | `oauth-consent-login` | 单棵 | 同上 |
| 已授权过提示条（**r2 新增**） | `oauth-consent-existing-notice` | 单棵 | 同上 |
| 禁授 scope 列表（**r2 新增**） | `oauth-consent-forbidden-scopes` | 单棵 | 同上 |
| 错误原因 / 返回首页（**r2 新增**） | `oauth-consent-error` / `oauth-consent-back` | 单棵 | 同上 |
| 加载骨架 / 重试（**r2 新增**） | `oauth-consent-skeleton` / `oauth-consent-retry` | 单棵 | 同上 |
| 提交失败提示（**r2 新增**） | `oauth-consent-submit-error` | 单棵 | 同上 |

**移动端描边 hover-only 规则的可断言判据（r2 补，design-review §4.3 末条）**：在 `hover: none` 媒体下，`revoke-grant-{id}` 的 `opacity === 1` 且 `toBeVisible()`（`DESIGN.md:271`：hover-only 动作在触屏必须常显）——给 P6 一个可断言的判据而非目测。

## 5. `env_constraints` 与 `minimal_validation`

见**文件末尾**同名块。`minimal_validation.result: confirmed`（9 组隔离实测，非推演）。

## 6. 实现完成的标志（供 P3/P5 判定）

1. `decide()` 是 L4 的**唯一**出口：`grep -rn "is_public or is_admin\|not entry.is_public and not is_admin" backend/peekview/` = **0 命中**
2. `classify()` 是判别的**唯一**出口：`grep -rn "_looks_like_jwt" backend/peekview/` = **0 命中**；`grep -c "def classify" backend/peekview/security/credential.py` = 1
3. `auth.py` 内**无** AS 代码：`grep -rniE "oauth|grant|authorization_server" backend/peekview/auth.py` = **0 命中**（BDD-26）
4. OAuth 关闭时 `app.routes` 无 `oauth`/`.well-known` 路径（BDD-24）
5. `.well-known/*` 在 `Accept: */*`、`application/json`、`text/html` 三种下**均** `200 application/json`，且在「`server.api_key` 未设 / 已设」两种配置下均成立（BDD-16/17/18/19）
6. `tests/test_tpv0107_access_decision.py` 覆盖 Q16 表 6 行 + I1/I2/I3 各自的正反例（BDD-30/31/32）
7. `docs/architecture/authz-model.md` 含 58 行 + 6 工具全表，且每行归属唯一（BDD-29）
8. `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 在 Desktop Chrome + Mobile Chrome 两 project 下全绿（BDD-41 双视口），且所有 `Settings` 域 testid 用 `.desktop-only` / `.mobile-only` 作用域前缀定位（§4.3）
9. `scripts/measure-revocation-latency.py` 输出四类撤销的「方法 / 实测值 / 环境」三字段（BDD-21）
10. **（r2 新增，B1）`scopes` 归一表有表驱动测试**：`tests/test_tpv0107_grant_protocol.py` 覆盖 9 种输入（`API_KEY` 的 `NULL`/`""`/`"read"`、`OAUTH` 的 `None`/`∅`/`{"read"}`、`SESSION_JWT`、`MASTER_KEY`、`SHARE_TOKEN`）—— 且**存量 `pv_`（`NULL`）读/写/删均放行**、**OAuth `None`/`∅` 均拒**（我已用 `.agate-tmp/p2-arch-r2/b1_scopes_matrix.py` 跑通 17/17，见 §2 Q4 补充）
11. **（r3 修 N6 / r4 修 N6b：原断言自指、无判别力）`user_permission` 全文只有一个定义**：
    - `grep -c "def user_permission" backend/peekview/` = **1**
    - **设计文档内** `grep -c "^UserPermission(credential, scope_action) ->" P2-design.md` == **1** —— `^` 锚定行首，仅命中形式化块签名行（不命中断言自身行），故有判别力
    - 旧断言 `grep -c "UserPermission(user, action)  ="` 只出现在断言自身里 ⇒ 恒为 1，**已废弃**
    - `tests/test_tpv0107_access_decision.py` 覆盖 §2.16.9(a) 的 9 行实测项 + 7 个 P1 硬性场景
12. **（r2 新增，B2）L4 内不出现 `is_admin`**：`grep -c "is_admin" backend/peekview/security/resource_policy.py` = **0**（admin 只经 L3 的 `authority.scope` 影响 L4）
12b. **（r2 新增 / r3 扩，L4 action 分档）同一组谓词在不同 action 上不等价**：`tests/test_tpv0107_access_decision.py` 必须含这五条红灯 ——
    ① **非 owner 写他人公开 entry → 拒** ② **team 成员写/删 team entry → 拒** ③ **team 成员 + 团队 owner read/download team entry → 放行**（r3 加团队 owner）
    ④ **team 成员 `POST /shares` on team entry → 拒**（r3 加，N5b 补实测：404）⑤ **团队 owner（无 `team_members` 行）读 team entry → 放行**（r3 加，§2.16.4）
    依据：`.agate-tmp/p2-arch-r2/l4_action_dependence.py` + `.agate-tmp/p2-arch-r3/{probe_team_owner,probe_share_paths}.py` 隔离实例实测。
    若 L4 写成"无参统一谓词"，②会静默变绿（放行）而①会变红——本项用于捕捉"成员可读被错算成成员可写"；⑤用于捕捉漏 `team_owner` 谓词。
12c. **（r3 新增，X3/X4）资源形状与无资源路径的机械断言**：
    - `decide()` 对**五类** `resource.kind` 均可判定：`tests/test_tpv0107_access_decision.py` 各一条 —— `Entry` / `Team` / `ApiKey` / `EntryReadStats` / `Container`
    - **admin 对他人 team 的 5 项操作仍 404**（`GET` / `PATCH` / `POST members` / `DELETE members` / `DELETE team`，r3 实测基线）
    - **admin 撤销他人 `ApiKey` 仍 200**、**非 owner 非 admin 仍 403**（`test_apikey.py:181` 的断言不变）
    - **admin 往他人 team 建 entry 仍 422**（`Container` 档位不含 `admin_domain`）
    - **`create_entry` / `POST /teams` 的 `resource` 是 `Container` 不是 `None`**：`grep -c "resource is None"` 在设计文档 ≥ **1**，且实现里 `decide(..., resource=None)` 的调用点**只在** 4 个列表/批量端点（`GET /entries` / `GET /teams` / `GET /stars` / `DELETE /stars`）
12d. **（r3 新增，X1/X2/N5）形式化的单一来源可机械校验**：仓库内 `grep -c "USER_ACTIONS *= *{"` 与 `grep -c "ACTION_TO_SCOPE *= *{"` 在 `backend/peekview/` 下**各 ≤ 1**（常量只能出自 `security/` 一处，由 `docs/architecture/authz-model.md` 的 `action_to_scope` 表派生）；且 `grep -c "expired"` 在 `security/` 下 = **0**（`EntryStatus` 无该成员）。
13. **（r2 新增，B-1）AS 路由注册在 catch-all 之前**：`test_tpv0107_wellknown.py` 加一条结构断言——`/api/v1/oauth/*` 与 `/.well-known/*` 在 `app.routes` 中的 index **均 < `serve_spa_catchall` 的 index**；且 `/oauth/authorize` 走 SPA（`GET` 返回 `text/html` 且含 `id="app"`）、`/api/v1/oauth/consent-context` 走 AS（返回 JSON）
14. **（r2 新增，B-2）`bdd-43` 双路由双 Accept**：`FRONTEND_ROUTES` 含 `settings` 与 `oauth/authorize`；`/settings`、`/oauth/authorize` 在 `Accept: application/json` 与 `*/*` 下**均 200 text/html 且不出现 "Entry not found"**
15. **（r2 新增，B-3a）确认页七态可观测**：E2E 用根元素的 `data-consent-state` 断言七态（`unauthenticated` / `invalid-client` / `scope-forbidden` / `already-granted` / `loading` / `load-failed` / `submitting`）；`ConfirmDialog` 按 `Escape` 触发 `cancel` 事件（`tests/test-frontend` 覆盖 + 8 个消费点无回归）
16. **（r2 新增，B-3b）BDD-44 可执行**：`make debug-seed` 后 `oauth_clients` 表含 `client_id='mcp'`（幂等，重复跑不报错）；按 `docs/process/oauth-deployment.md` 的 URL 完成一次授权后 `oauth_grants` 多 1 行、`/settings?tab=authorized-apps` 页面非空态
17. **（r2 新增，§7.4 C1+C2）client 管理端点的管理员保护与 scope 不可授予性**（可机械验证）：
    - **管理员保护**：`grep -c "Depends(require_admin)" backend/peekview/oauth/server.py` = **3**（三个端点各一）；且 `tests/test_tpv0107_oauth_lifecycle.py` 含三条红灯——非 admin 调 `POST`/`GET`/`DELETE /api/v1/admin/oauth/clients` 均 **403**（不是 404、不是 200）
    - **不计入业务 API**：Q13 的 58 计数断言保持——`sum(len(m) for m in app.openapi()["paths"].values())`（OpenAPI 操作数）在 OAuth 禁用实例上仍为 **58**；OAuth 启用后新增的路径**全部**落在 `/api/v1/admin/oauth/*` 与 `/oauth/*`、`/.well-known/*` 前缀下，**无一条**落在 Q13 的 4 类 scope 覆盖面内
    - **幂等**：`POST` 同 `client_id` 两次 → 首次 201 / 二次 200，`oauth_clients` 行数不增
19. **（r3 新增 / r4 增 CHECK-10 / r5 增 CHECK-11）设计的形式化与验收脚本同源**：P4 落地时 `docs/architecture/authz-model.md` 的 `action_to_scope`
    表与 `security/credential_limit.py` 的 `required_scope()` 必须与 §2.16.1 的 `<AUTHZ-SPEC>` **逐行一致**；
    校验方式：P5 复跑 `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_spec_derived.py`（**解析设计文档**，
    **12 项 CHECK 含 CHECK-10 对 `app.openapi()` 58 端点总账对账与 CHECK-11 `Container` 四场景求值**），全 PASS 才算实现没漂。这条是 r3–r5 的"脚本 ≡ 文档 ≡ OpenAPI"机制在 P5 的落点。
20. **（r4 新增 / r5 补 Z4）禁授端点 OAuth 阻断、`Container` 三层失败状态码与四分支、`Team` 成员可读**：
    - **Z1 全集阻断红灯**：使用**含全 4 个 scope（`read write share delete`）且属 admin 用户**的 `OAUTH_ACCESS_TOKEN`，调用 `POST /api/v1/apikeys`、`DELETE /api/v1/apikeys/{key_id}`、`POST /api/v1/auth/change-password`、`PATCH /api/v1/auth/me`、`DELETE /api/v1/auth/me`、`GET /api/v1/admin/stats`、`POST /api/v1/admin/oauth/clients` → **全部返回 403**；同时 `SESSION_JWT` / 存量 `API_KEY(scopes=NULL)` 调 `DELETE /api/v1/apikeys/{key_id}`（自己或 admin）仍 **200**、非 owner 非 admin 仍 **403**。
    - **Z2 / Z4 `Container` 三层状态码与四分支区分**：`POST /api/v1/entries` 在 `allow_anonymous_create=False` 匿名调用 → **401**（L3，`tests/test_apikey.py:356`）；OAuth token 缺 `write` scope 调用 → **403**（L2，BDD-23）；L4 四分支：① 已登录非成员（含普通用户及非成员 admin）传他人 `team_id`（`team_id != None`）→ **422**（`self_owned` 因 `team_id is not None` 必为 False）；② 已登录用户传未知 `team_id="no-such-team"`（不折叠为 `None`）→ **422**（`tests/test_team_validation.py:71-99`）；③ 已登录用户建个人 entry（`team_id=None`）→ **201**（`self_owned` True）；④ 匿名用户传 `team_id != None` → **422**（`public_container` False，`tests/test_team_validation.py:109-116`）。
    - **N10 `Team` 成员读 200**：非 owner 的 team 成员调 `GET /api/v1/teams/{slug}` 返回 **200**（`predicate_defs.team_member` 对 `Team` 取 `resource.key`）。
18. **（r2 新增，§7.4 C4+C5）slug 保留字守卫为派生式且对自定义 slug 生效**（可机械验证）：
    - **派生式（禁第二份副本）**：`services/entry_service.py`（或 `security/reserved_slugs.py`）中的保留字集合必须形如 `frozenset(FRONTEND_ROUTES) | {"api", "users", "health"}` —— 断言方式：**在测试里 monkeypatch `FRONTEND_ROUTES` 新增一个临时值**，该值作为 slug 提交 `POST /api/v1/entries` 必须被拒 ⇒ 若实现硬编码第二份列表，该断言**必然变红**（这是唯一能区分"派生"与"硬编码且当前恰好相等"的判据）
    - **逐路由守护**：`FRONTEND_ROUTES` 中**任一路由**（当前 6 项：`""` / `explore` / `login` / `settings` / `settings/apikeys` / `oauth/authorize`；空串与含 `/` 的项跳过）作为 slug 提交 `POST /api/v1/entries` → **4xx**（不是 200 建成功）
    - **静态补充项**：`api` / `users` / `health` 同判据 → 4xx
    - **不误伤自动 slug**：不传 `slug` 时（走 `generate_slug()` 随机 6 字符）仍能成功创建（回归保护，防守卫误拦）

## 7. 范围变更登记与边界声明

> 首轮原登记 2 条 `[SCOPE+]`。经主 Agent 反证 + 独立实测：**第 1 条已撤回**（推断错误，非真冲突，§7.1），**第 2 条已被采纳**（§7.2）。
> **r2 新增第 3 条（§7.4）**：OAuth client 管理端点 + `create_entry` 的 slug 保留字守卫 —— **主 Agent 已裁决采纳**（两条均采纳，附 5 条约束 C1–C5）。
> **r2 修复过程中新发现第 4 条（§7.5）**：P1 表四「team × 有效 JWT × write」期望 200，而**现状实测 404** —— **主 Agent 已裁决取实测 404 并亲自更正 P1**（`[BASELINE_CHANGE]`，`P1-requirements.md:158`）。
> ⇒ 当前状态：**§7.1 撤回 / §7.2 已采纳 / §7.4 已采纳 / §7.5 已按裁决取 404**。**无待裁决的 `[SCOPE+]`**。
> **`P1-requirements.md` 由主 Agent 修改（本轮 P2 未改它，只引用 `[BASELINE_CHANGE]`）；未新增 BDD 编号，BDD 总数仍 45。**
> ✅ **（r3 修 N7）§7.5 的 delete 格已裁决完毕，全文无"待复核"项**：主 Agent 已按实测取 **404** 并亲自更正 P1
> （`P1-requirements.md:158`，`[BASELINE_CHANGE]` ×2 —— write 与 delete 两格）。r3 的 `verify_spec_derived.py`
> 解析当前 P1 表四共 12 行，其 `team × 有效 JWT(A)` 行 read/write/download/delete = **200/404/200/404**，与设计逐格一致。

### 7.1 [已撤回] BDD-2 与 L4 统一化的"冲突" → **已核实为非冲突**

> 本节原登记一条范围变更（声称「L4 统一化后 BDD-2 的 delete 列 3 格会由 200 变 404 ⇒ 与『48 格逐格一致』冲突」）。
> **主 Agent 反证 + 本轮独立实测确认：该推断不成立，是我的推演错误，登记撤回。BDD-2 不需要任何改动。**

**代码结构（本轮实测行号，`entry_service.py` 共 1455 行）**：

| 位置 | 内容 | 与 L4 检查的先后 |
|---|---|---|
| `entry_service.py:993` | `if allow_local: return self.delete_entry_by_api_key(slug)`（旁路早退） | **在最前** |
| `entry_service.py:997` | `if is_api_key_auth: return ...`（master key 早退） | 第二 |
| `entry_service.py:1001` | `if current_user_id is None: raise NotFoundError`（匿名早退） | 第三 |
| `entry_service.py:1010/1015/1017` | 三处 L4 检查（visibility / owner null / ownership） | **在三个早退之后** |

**推论**：`allow_local` 是函数首部早退，位于所有 L4 检查**之前** ⇒ 匿名/过期/错签名请求在 `:993` 就已 `return`，**根本执行不到** `:1010/1015/1017`。把这三处改成 `decide()` 对 `allow_local` 路径**零影响** ⇒ delete 列 3 格保持 200。

**实测验证（不是读码后的口头结论）**：`.agate-tmp/p2-arch/probe_allolocal_order.py` 用「模拟改造后」的 `delete_entry`（三处 L4 替换为**无条件拒绝的极严 `decide`**，其余含 `:993` 逐字保留）跑四个用例：

| 用例 | 设定 | 实测结果 |
|---|---|---|
| ① | 真实 `delete_entry`, `allow_local=True` | 删除成功，entry **真被删**（现状基线） |
| ② | 真实 `delete_entry`, `allow_local=False`, 匿名 | **NotFoundError（正确拒）**，entry 未被删 |
| ③ | **模拟改造后**, `allow_local=True` | 删除成功，entry **真被删** ⇒ 旁路不受 L4 统一化影响 |
| ④ | **模拟改造后**, `allow_local=False`, 匿名 | **NotFoundError（正确拒）** ⇒ 改造后的 L4 确实在拒匿名 |
| ⑤ | 模拟改造后, 授权 owner | NotFoundError（极端严格设定下的预期；真实 `decide` 对 owner 会放行） |

⇒ 用例 ③ 与 ① 结果一致（都为 `False`=真删）而 ④ 被拒，直接证明"早退在 L4 之前生效"。

**BDD-2 无需改动**：P1 原文已自行处理该口径 —— §3.1 BDD-2 明写「delete 列须在『未设/已设 master key』**两种配置下分别记录**，并标注每格属于"授权判定"还是"local 旁路"」，且 §1.2 表四 ※ 注已说明只有「有效 JWT」行反映真实授权判定。故原建议的修法 ①② **均不需要**，`P1-requirements.md` 保持不动。

**这条错误推断的教训（登记以防复发）**：我把 §1.1 与 §2 Q15 自己写对的边界（"保留 `:993` 早退分支"）在 §7.1 反向推成了"旁路会随 L4 统一化而收敛"，三处（§1.2:146 / §7.1 / Q15）自相矛盾而未被自查抓到。根因是**只读 `:1010/1015/1017` 三行、没有读函数首部**就推断控制流顺序。r2 已把 §1.2:146 也改为与 Q15 一致的表述（"这不收敛旁路"），全文口径统一。

### 7.2 [已采纳] BDD-29 的 58+6 行全表交付阶段 = P4（主 Agent 裁决）

```
[已采纳] 发现：BDD-29 判据①要求"对照表存在且 58+6 行齐全"，该表是 docs 交付物。
         建议落点：P4（随 b2 交付 docs/architecture/authz-model.md），而非 P8——因为:
         · P3 的 scope 红灯用例需要该表作为期望值来源（否则 58 行期望值散落在测试里）
         · 本 P2 的 Q13 已给出全 58 行归组，P4 只是落成文档形态
         影响：P8 的 C31 文档清单少一项；受影响包 [docs]
         注：本文件 Q13 已实质完成推导，此条只是交付阶段归属，**不阻塞**
```

**裁决状态：主 Agent 已采纳**——BDD-29 的 58+6 行对照表**由 P4 随 b2 交付**（落 `docs/architecture/authz-model.md`），不在 P8。理由被确认成立：P3 的 scope 红灯用例需要该表作为期望值来源。
⇒ 对 P4 的约束：**b2 批次必须产出该文档，且表格齐全 58+6 行**（b2 的 `output` 已含 `docs/architecture/authz-model.md`）。

### 7.3 与 D1 / D4 / 8.3 的一致性声明（逐条可判定，未推翻任何已定决策）

| 已定决策 | 本设计的遵守方式 | 反证检查点 |
|---|---|---|
| **D1 含义 1**：AS 代码边界独立，不与 `get_current_user`/JWT 同文件 | AS 全实现落 `backend/peekview/oauth/` 六模块；`auth.py` 只改判别入口，**不含**任何 AS 路由或 grant 持久化 | §6 完成标志 3：`grep -rniE "oauth|grant|authorization_server" backend/peekview/auth.py` = 0 命中（BDD-26） |
| **D1 含义 2**：不新增进程/端口/容器 | AS 由**现有** `create_app()` 条件装配、现有 uvicorn 承载；**候选方案 C（Node 侧 AS）因此被排除**（§1.4） | §6 完成标志 4 + BDD-27：`make debug` 后监听端口数不变 |
| **D1 含义 3**：状态设计可分离 | AS 三表 `user_id` **不建外键**（MV-4 双分支实测裁决）⇒ 无同库耦合，未来可拆库 | §5 MV-4：`PRAGMA foreign_key_list(<as_table>)` = `[]` |
| **D4**：最小 Scope / 粗粒度 / 粒度由 58×6×风险表推出 / API Key 保留兼容且不强制 Key Scope | Q13 逐条推导出 **4 类**（read/write/share/delete）+ 4 组"不可授予"；`ApiKey.scopes` 可空且**列 `NULL` = 全权**（Q4 + 归一表）。**（r3 补 N8）§7.4 新增的 3 个 `admin/oauth/clients` 端点不计入 58、不被任何 scope 授予（C2）⇒ 不改变「最小 Scope」结论** | §2 Q13 的 58 行全表（合计 = 58 ✓）；`ApiKey` 既有 9 字段一列不改；§6 第 17 条的 OpenAPI 操作数在 OAuth 禁用实例上仍为 58 |
| **8.3 / I1**：交集非并集，Scope 不能提权 | `allow = user_permission ∧ credential_limit ∧ resource_policy`（`access_decision.py` 唯一实现） | BDD-30 正反例：Grant 含 write 但 User 无权写 → 拒；同 Grant 对有权限资源 → 成功 |
| **8.3 / I2**：缺省拒绝，无 scope ≠ 无限 scope | `credential_limit`：`normalize_scopes(credential) is None` → **False**（**按 kind 归一后才判**，归一表见 §2 Q4 补充）；`EntryShare` 归一得 `{"read"}`（Q14，故不触发 I2）；`ApiKey` 的列 `NULL` → `ALL_SCOPES`（D4 兼容，非 I2 作用域） | BDD-31 正反例 + BDD-23 的"`scope` 为空/缺失不得放行" |
| **8.3 / I3**：L4 不被 L2 短路 | admin 被定位为 **L3 因子**而非 L4 旁路（Q16），`resource_policy` 对 admin 无特例 | BDD-32：admin + read scope 访问需 team 成员资源 → **拒**；§5 MV-3 量化现状对比表。**（r3 补）`<AUTHZ-SPEC>` 的 `kind_tier.Team` / `kind_tier.Container` 均无 `admin_domain` 谓词**，由 `verify_spec_derived.py` 的 CHECK-8 机械断言 |
| **8.5 不重开** | 本轮**未发现**足以推翻 D1/D4/8.3 的实际技术约束 ⇒ **不触发**「证据+影响+替代方案」三件套 | 见 §1.4 候选方案 C 的排除依据：三条均为 D1 明文判据，不属"更完善"式扩边 |


### 7.4 [已采纳] OAuth client 管理与 slug 保留字守卫（r2 登记 → 主 Agent 已裁决采纳）

**裁决状态：主 Agent 已采纳（两条均采纳）。** 以下是采纳后的**约束条款**——P4 实现必须逐条满足；不满足视为 `[DEVIATION]`。

```
[SCOPE+] 发现：两处在首轮未登记、但本任务必须做才能让既有 BDD 可验的改动
  ① AS 需提供管理员面的 OAuth client 管理端点
     POST   /api/v1/admin/oauth/clients   （创建/幂等确保）
     GET    /api/v1/admin/oauth/clients   （列表，P6 核对用）
     DELETE /api/v1/admin/oauth/clients/{client_id}（撤销）
     必须做的理由：BDD-44 的链条第一环「第一个 client 从哪来」在 P2 无定义，
       而 client_registration 默认 disabled（无 DCR）⇒ 没有任何途径产生第一个 client
       ⇒ BDD-44「按文档 seed 后有内容」不可执行。且 scripts/seed-debug.py 是纯 HTTP
       脚本（实测 requests.post/get/patch，无 DB 直连）⇒ seed 造 client 必须走 HTTP。
     影响：新增 3 个 admin 路由。**不计入** Q13 的 58 个业务 API（归入「不可授予·禁止
       → admin/*」组的新增项，不被任何 scope 授予 ⇒ 58 计数不变）。
       **不新增 BDD 编号**（BDD-44 seed→有内容 + BDD-25 不引入外部依赖已覆盖）。

  ② create_entry 的自定义 slug 加保留字守卫
     必须做的理由：B-2 把 settings 加入 FRONTEND_ROUTES 后，slug=settings 的 entry 短链会失效。
       实测 create_entry 对自定义 slug 无任何保留字校验（`entry_service.py:234-240` 只校验
       SLUG_PATTERN 与长度）⇒ 该隐患本就存在、本任务只是让它多一个触发点。
       不加守卫则只是缩小冲突面而非消除（治标不治本）。
     影响：create_entry 增加一次校验。实测 backend/tests/ 与 frontend-v3/e2e/ 下
       `slug="settings"|"explore"|"login"` **零命中** ⇒ 回归面为零。
```

#### 约束条款（主 Agent 裁决时点名，P4 必须满足）

| # | 约束 | 落点 | 守护断言（见 §6） |
|---|---|---|---|
| **C1** | 三个 client 端点**必须** `Depends(require_admin)` 保护 | `oauth/server.py`；仿 `api/admin.py` 的 **9 处** `Depends(require_admin)` 先例（实测 `:25/33/44/55/67/80/89/98/110`） | §6 第 17 条 |
| **C2** | 三个端点**不得计入** Q13 的 58 个业务 API；归入「不可授予·禁止 → `admin/*`」，**不被任何 scope 授予** | Q13 全表 / `docs/architecture/authz-model.md` | §6 第 17 条（含 `app.openapi()` 计数不变断言） |
| **C3** | **不新增 BDD 编号**：BDD-44 + BDD-25 已覆盖；P1 不改 | §7 本节 / §6 第 16 条 | — |
| **C4** | **保留字集合必须"从 `FRONTEND_ROUTES` 派生 + 补充静态项"**，形式为 `frozenset(FRONTEND_ROUTES) \| {"api", "users", "health"}`；**禁止硬编码第二份列表** | `services/entry_service.py`（或新建 `security/reserved_slugs.py`） | §6 第 18 条 |
| **C5** | slug 守卫必须对**自定义 slug** 生效（`slug is not None` 分支），不对自动生成的随机 slug 生效 | `entry_service.py:234-240` 的 `if slug:` 分支内 | §6 第 18 条 |

> **C4 为什么是硬约束（不是因为"更优雅"）**：B-1/B-2 暴露的根因**正是同一信息存在两处独立副本**——`FRONTEND_ROUTES` 在 `main.py:25` 一份、路由在 `router.ts` 另一份，二者靠人工同步，于是 `settings` 漏登记、`oauth/authorize` 双归属。若 slug 守卫再硬编码一份路由名列表，**未来新增前端路由时会第三次漏**。派生式写法让"新增前端路由"与"禁止该 slug"成为**同一个动作**，从结构上消灭这一类缺陷。派生方向：`entry_service` 从 `main.py` 导入 `FRONTEND_ROUTES`（单向依赖，`main` 不反向依赖 service，无循环）。

### 7.5 [已按主 Agent 裁决取实测 404] P1 表四 team 行两格期望值与实测不符

**裁决状态：主 Agent 已裁决「取实测 404」，并亲自修改 P1 基线（带 `[BASELINE_CHANGE]` 标注）。**

- `P1-requirements.md:158` 现为：`| | 有效 JWT（A） | 200 | **404 〔BASELINE_CHANGE〕** | 200 | **404 〔BASELINE_CHANGE〕** |`
  —— **两格均已按实测更正**：write 200→**404**、delete 200→**404**（r3 逐字读取确认，`BASELINE_CHANGE` 计数 2）
- `P1-requirements.md:162-172` 含完整 `[BASELINE_CHANGE: 2026-11-29，主 Agent 批准]` 说明节（独立实测数据 + 三条依据 + 对 BDD 的影响 + 写入方式说明）
- **本轮 P2 只引用不复述、不改 P1**（P1 md5 `2cddd6a02bc899f0022bd10c27bfe5ce`，mtime 08:00:39，由主 Agent 修改）

#### 我按 Given 字面复现的实测（`.agate-tmp/p2-arch-r2/final_probe.py` + `del_proof.py`）

严格按 P1 表四 Given 构造（bb b=首个注册用户=admin 且为 owner；aaa=普通用户，加入 team 成为**非 owner** 成员；entry 由 bbb 建、`team_id` 指向该 team）。**DB 状态已核对**：`entries.owner_id=1(bbb)` / `teams.owner_id=1(bbb)` / `team_members` 含 aaa ⇒ 构造与 Given 完全一致。

| 路径 | 实测 | P1 表四（原） | 判定 |
|---|---|---|---|
| read | **200** | 200 | ✓ 一致 |
| download | **200** | 200 | ✓ 一致 |
| **write** | **404** | ~~200~~ | ✓ **P1 已改 → 404**（`[BASELINE_CHANGE]`） |
| **delete** | **404** | ~~200~~ | ✓ **P1 已改 → 404**（`[BASELINE_CHANGE]`，r3 确认已落地） |

#### 第二个格子：delete 也应为 404（**已裁决 → 取 404 并写入 P1**）

**`del_proof.py` 的三重验证**（隔离实例，ASGITransport）：

```
① aaa（非 owner 成员）DELETE d1        -> 404
   事后 bbb（owner）复读 d1            -> 200   ← entry 仍在 ⇒ 404 来自授权拒绝，不是"删了但报错"
② bbb（owner）DELETE d2               -> 200   ← 对照：delete 功能本身正常
⇒ 非 owner 成员 delete = 404，而 P1 表四该格写 200
```

**为什么它不是 `allow_local` 旁路造成的差异**：`api/entries.py:478` 的 `allow_local = no_server_auth and current_user is None` —— **有效 JWT(A) 是已认证用户（`current_user` 非 None）⇒ 不走旁路** ⇒ 该格是**纯 L4 授权判定**，不受 ※ 注（旁路说明）覆盖。

**为什么 P1-review 的 WARNING-新3 得出「数值不受影响」**：该 WARNING 已发现"探针用 `hdr_owner` 建 team entry ⇒ 实际 owner=A（A 兼 owner+member）"，但结论写"数值不受影响（valid 200×4）"。**根因是探针测的是 owner 自己**——`ensure()`/`mk()` 全用 `hdr_owner`（`probe-runtime-baseline.py:486-497`），所以 `valid_jwt` 那一格永远是"owner 操作自己的 entry" ⇒ 必然 200。**按 Given 严格构造（A 为非 owner）后，write 与 delete 都变 404。** 本轮我先跑了官方探针（`.agate-tmp/p2-arch-r2/baseline-rerun/out.json`）确认它仍给 `valid_jwt: write 200/delete 200`，再按 Given 重构造才复现，两条路径都留证。

#### 对 L4 设计的影响（已按此定稿）

`resource_policy(resource, authority, action, credential)` 的分档表现已与实测一致：
- **read / download 档**：`is_public ∨ owner ∨ team 成员 ∨ (scope="ALL" ∧ team_id IS NULL) ∨ Grant 封闭键`
- **write / delete / share 档**：`owner ∨ (scope="ALL" ∧ team_id IS NULL)` —— **不含 team 成员、不含 `is_public`**

⇒ 主 Agent 裁决「取 404」时我 S18（team 成员写）的期望标定**无需改动**（原本就按实测 404 立）。
**delete 格已由主 Agent 一并更正为 404**（r3 确认落地）⇒ **`<AUTHZ-SPEC>` 的 `kind_tier.Entry.delete` 无需任何改动**
（`[owner, admin_domain]` 本就不含 `team_member`）；原「若判定 200 则需给 delete 档加 team 成员谓词」这一假设分支
**已随裁决失效，r3 已删除**——保留它会让 P4 误以为 delete 档可能含 team 成员。

## UI 设计

### 渲染形态声明（必填，与 P1 形态声明一致）

- 渲染形态: `layout`（布局型）—— 本次前端改动是常规页面与列表/弹窗：一个「已授权应用」管理区域（列表 + 撤销按钮）与一个「授权确认」页（表单 + 同意/拒绝按钮）。不涉及 Canvas / WebGL / 图表 / 模型 / 特效，也不涉及时序动画或帧序列（与 P1 frontmatter `ui_render_shape: layout` 一致）
- 适用维度: `布局结构` / `交互行为` / `视觉呈现`（与 P1 `ui_ux_dimensions` 一致，三维全在 `_FRAMEWORK_DIMS` 内，无扩展维度）
- 遵循 `DESIGN.md`：Settings 桌面横向 tabs / 移动堆叠 sections（`DESIGN.md:201-202`、`:275`）；断点 Mobile ≤640 / Tablet 641-1023 / Desktop ≥1024（`DESIGN.md:262-266`）；触摸目标 ≥44px（`DESIGN.md:270`）、正文对比度 ≥4.5:1（`DESIGN.md:289`）

### 路由归属决策（r2 新增，回应 B-1 / B-2）

> 评审打回的两条都是"同一路径有两个主人"或"路径没登记"。本节把**每个 URL 归谁处理**钉死，是后续所有 UI 条目的前提。

#### B-2：`/settings` 必须登记进 `FRONTEND_ROUTES`（修既有缺陷，非本任务引入）

**现状实测**（`.agate-tmp/p2-arch-r2/b1b2_routing_probe.py`，隔离实例 + `httpx.ASGITransport`）：

| 路径 | `Accept: application/json` | `Accept: */*` | 判定 |
|---|---|---|---|
| `/settings` | **`404 {"code":"NOT_FOUND","message":"Entry not found: settings"}`** | 200 text/html | **假绿**：只有 html 分支对，json 分支把它当 entry slug 查 |
| `/settings/apikeys` | 200 text/html | 200 text/html | 已登记，正确 |
| `/login` | 200 text/html | 200 text/html | 已登记（但前端无该路由，A9 死配置，不在本次范围） |
| `/oauth/authorize` | 404 Entry not found | 200 text/html | 未登记（本次新增项） |

**裁决**：**把 `"settings"` 加入 `FRONTEND_ROUTES`**。理由与风险评估：

- **这是既有缺陷的修复**：白名单里只有 `settings/apikeys`（给旧短路由用），`router.ts:28-30` 现为 redirect ⇒ `/settings` 从未被登记。BDD-43 要求「以两种 Accept 分别访问**这两个路由**」⇒ 已授权应用页那一半**必 FAIL**。不修则 BDD-43 无法通过。
- **修复后实测**（同上探针）：`FRONTEND_ROUTES` 加入 `settings` 后，`/settings` 双 Accept **均 200 text/html** ⇒ BDD-43 两半都可过。
- **对既有 `/{slug}` 解析的影响评估**：`_is_frontend_route("settings")` 由假变真 ⇒ catch-all 的 `resolve_entry_raw` 分支（`main.py:611`）与 `_slug_exists` 注入分支（`main.py:619`）对 `settings` **都不再执行**。风险 = 若存在 slug 恰为 `settings` 的 entry，其 `/{slug}` 短链会失效。
  - **判断依据（实测）**：`slug` 规则为 `^[a-z0-9_-]+$`（`models.py:26`，**允许 `settings`**），且 `create_entry` 对自定义 slug **无保留字守卫**（`entry_service.py:234-240` 实测只校验 `SLUG_PATTERN` 与长度）⇒ 理论上用户**可以**建出 slug=`settings` 的 entry。
  - **但实际冲突面为零**：① 自动生成的 slug 是随机 6 字符（`generate_slug`，`models.py:39-46`）⇒ 不会撞 `settings`；② 仓库内 `scripts/seed-data/` 的 24 个 `meta.json` **均未指定 slug**（全部 `slug=None` ⇒ 走随机）⇒ **seed 数据无冲突**；③ 全仓 `grep 'slug="settings"'` **零命中**。
  - **缓解（登记入 §8 批次与 §6 完成标志）**：P4 在改白名单的同批，为 `create_entry` 的**自定义 slug** 加**保留字守卫**（拒绝 `FRONTEND_ROUTES ∪ {"api","users","health"}` 中的值），把"用户可以建出遮蔽前端路由的 slug"这个**既有的**隐患一并闭合。这不是扩大范围——不加守卫的话，本任务只是把冲突概率从"任意前端路由 × 任意用户"缩到"未登记路由 × 任意用户"，治标不治本。
- **不选"收窄 BDD-43 到只测新路由"**（评审候选 B）与"只测 html"（候选 C）：C 会把 BDD-43 的存在理由（防 Agent 用 json Accept 撞 404）废掉；B 与 P1 原文"这两个路由"直接冲突且用户实际走 json 仍看到 `Entry not found`。**选 A 是唯一让 BDD-43 真正可验的选项。**

> `[SCOPE+]` 说明：**本项不新增 `[SCOPE+]`**。BDD-43 原文已含"这两个路由"，登记 `settings` 属于**满足既有基线**而非扩大范围；评审 §2 B-2 候选 A 标注的"超出 P1 声明范围，需 `[SCOPE+]`"我**不采纳**——P1 §3.11 BDD-43 的 Given 明写"新增的授权确认页**与已授权应用页**路由已注册"，「已授权应用页」是 P1 点名的判据对象，其路由登记是 BDD-43 的**直接要求**。仅把"slug 保留字守卫"登记为**新增改动点**（已在 M2/§8 列明落点，属实现细节而非范围扩张）。

#### B-1：`/oauth/authorize` 的归属决策（选定候选 A：SPA 壳 + 前端 fetch 拿上下文）

**归属划分（一张表钉死，消除双主人）**：

| URL | 归谁 | 行为 | 为什么 |
|---|---|---|---|
| `GET /oauth/authorize` | **SPA 壳（前端）** | `FRONTEND_ROUTES` 已登记 ⇒ 返回 `index.html`，由 `OAuthConsentView` 挂载 | 与 `/settings` 同形状（既有 SPA 架构）；BDD-42 要求"用户在确认页选择同意/拒绝" ⇒ 必须有真实 SPA 页面 |
| `GET /api/v1/oauth/consent-context` | **AS（后端）** | 校验 `client_id` / `redirect_uri` / `response_type` / PKCE 参数 → 创建 **pending 授权请求行** + 生成 `csrf_token` → 返回 JSON `{client_name, client_id, scopes[], csrf_token, expires_at}` | **校验必须在服务端且先于页面渲染**（client 无效/redirect_uri 不合法要让前端能呈现错误态，见 B-3a 状态 2）；pending 行本来就要建（存 PKCE challenge），顺手写入 `csrf_token_hash` |
| `POST /api/v1/oauth/authorize/consent` | **AS（后端）** | 要求 `X-CSRF-Token` + `Origin` 校验 → 比对 pending 行 → 消费（置 used）→ 同意则建 `OAuthGrant` + 签发 token，拒绝则不产生任何记录 → 返回 `{redirect_to}` | Q8 的落点；**不得返回 2xx 本页面 HTML**（BDD-45 要求 403/非 2xx 时无副作用） |
| `POST /oauth/token` · `POST /oauth/revoke` · `GET /.well-known/*` | **AS（后端）** | 标准 OAuth 端点 | 非 SPA 路径，不进白名单 |

**四件必须写清的事（评审 B-1 的修法要求）**：

1. **谁渲染确认页**：**SPA**（`OAuthConsentView.vue`）。AS **不渲染任何 HTML**。理由见下方候选权衡表。
2. **`csrf_token` 从服务端到前端的确切载体**：**JSON 响应体字段 `csrf_token`**，由 `GET /api/v1/oauth/consent-context` 返回；前端提交时放 **`X-CSRF-Token` 请求头**。**不用** `<script>` 注入（CSP `script-src 'self'` 会拒内联）、**不用** URL fragment（会进历史/可被读）。pending 行里只存 `csrf_token_hash`（HMAC），不存明文。
3. **`getConsentContext()` 与 `GET /oauth/authorize` 的关系**：**是两个端点，不是同一个**。`GET /oauth/authorize`（页面 URL，浏览器导航）→ SPA；`GET /api/v1/oauth/consent-context`（XHR，取自页面 URL 的 query 参数原样转发）→ AS。⇒ 前端 `api/oauth.ts::getConsentContext(params)` 调**后者**，不调前者。命名上刻意区分：前者是 OAuth 协议入口（用户可见 URL），后者是本项目内部的上下文端点。
4. **`FRONTEND_ROUTES` 最终内容**（精确）：`{"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"}`。**注意 `oauth/authorize` 仍在白名单内**（因为浏览器导航走它），但**AS 路由挂在 `/api/v1/oauth/*` 下**（不在白名单、也不与 SPA 路径重叠）⇒ **一个路径只有一个主人**，矛盾消除。

**三种候选的权衡与选择理由**：

| 候选 | 形状 | 优点（真优势，非陪衬） | 缺点/风险 | 裁决 |
|---|---|---|---|---|
| **A. SPA 壳 + 前端 fetch 拿上下文**（**选定**） | `/oauth/authorize` 登记白名单 → `index.html`；`OAuthConsentView` 挂载后调 `getConsentContext()` 拿 `{client_name, scopes, csrf_token}` | ① 与现有 SPA 架构完全一致（`/settings` 就是这个形状），**零第二前端**；② csrf token 走 JSON body + header，**不依赖 `<script>` 注入，CSP 压力最小**（`script-src 'self'` 无需加 nonce）；③ 错误态（client 无效 / scope 超权）由前端统一渲染，与「已授权应用」列表共用组件体系 | 多一次往返（首屏到可交互约 2 RTT）；**校验失败态必须由前端处理**（故 B-3a 的七态表是必需项而非可选项） | **选 A** |
| B. AS 端点直接返 HTML，内嵌 token | 不登记白名单；AS 渲染自己的 HTML 页（含 `<script>window.__CONSENT__`） | ① 单次往返；② csrf token 与服务端 pending 行**强一致**（同一个响应生成） | ① 等于在 SPA 之外**再建一个第二前端**（模板/样式/主题/i18n 全部重做）；② 内联 `<script>` 与 `main.py` 的 CSP（`script-src 'self'` 拒内联）冲突，需额外 nonce 机制；③ 与「单一前端」原则冲突（虽不违反 D1 的"不新增进程"） | 排除 |
| C. 前端整页路由 + token 走 URL fragment | AS 返 `302 → /oauth/consent#<one-time-token>`，`/oauth/consent` 是纯前端页 | ① 责任最清晰（AS 管校验、SPA 管呈现）；② fragment 不进 Referer/日志 | ① 新增**第二个**前端路由 + 第二个白名单项；② one-time token 的有效期/复用窗口需再定义一套；③ 多一次重定向 | 排除 |

**为什么选 A 而不选 C（C 也很干净）**：C 的"责任更清晰"是真的，但代价是**多一个路由 + 多一套 one-time token 生命周期**（B-3a 已要写七个状态，再加一套 token 语义会让 P4 的实现面显著变大）。A 的"多一次往返"在确认页这个**低频、非数据密集**的场景上不构成体验问题（用户一生点几次），而**它在 CSP 与组件复用上省下的复杂度是确定的**。⇒ 用**确定的实现复杂度下降**换**不可感知的 2 RTT**，净收益为正。同时 A 把"校验失败"显式变成前端的错误态（B-3a 状态 2/3/5），而不是靠服务端返回一个 HTML 错误页——这与本任务"统一的 feedback 体系（`useToast`/`EmptyState`）"方向一致。

#### B-3b：第一个 OAuth client 从哪来（选定 `seed-debug.py` 造 client + 文档写"再走一次授权"）

**问题**：BDD-44 的链条是「client 存在 → 拿到 authorize URL → 登录 → 同意 → grant 落库」。链条**第一环（第一个 client 从哪来）在原设计中零定义**——`client_registration` 默认 `disabled`、`scripts/seed-debug.py` 与 `seed-data/` 对 `oauth|grant|授权` **零命中**（本轮复核成立，见 F9）。⇒ 部署文档的作者（P4/b14）只能自己发明 SQL，而 P1 明确否决了"改 seed 直接造 grant"（循环依赖：造 grant 依赖 OAuth 已实现）。**区别在于：P1 否决的是"造 grant"，不是"造 client"。**

**裁决（选 C + A 组合：seed 造 client + 文档写明"再在浏览器完成一次授权"）**：

| 环节 | 由谁产生 | 具体形态 | 为什么 |
|---|---|---|---|
| **第 1 环：client 存在** | **`scripts/seed-debug.py`**（扩展现有脚本，新增一段） | seed 调 **AS 的管理 API** 创建/确保一个固定 client：`client_id=mcp`、`redirect_uri=http://127.0.0.1:8889/callback`、`client_name="PeekView MCP Server"`、`grant_types=["authorization_code","refresh_token"]`、`token_endpoint_auth_method="none"`（public client，配 PKCE） | ① **"按文档 seed" 有确定含义**（一条命令）；② 不造 grant ⇒ 不违反 P1 对方式①的否决；③ 与 Q6 的 `client_id=mcp` 天然对齐；④ **幂等**（沿用 seed 现有风格：存在则跳过） |
| **第 2 环：拿到 authorize URL** | 文档给可复制的 URL 模板 | `http://127.0.0.1:8888/oauth/authorize?response_type=code&client_id=mcp&redirect_uri=...&scope=read+write&code_challenge=...&code_challenge_method=S256` | 文档必须给**完整可粘贴**的 URL（含 PKCE challenge 的生成方式，否则用户拼不出来） |
| **第 3 环：登录 → 同意** | 人（浏览器） | 用 alice / `testpass123` 登录 → 确认页点「同意」 | 这正是 BDD-44 要验的人工路径 |
| **第 4 环：grant 落库** | AS（真实授权流程） | `oauth_grants` 出现 1 行 | 页面因此有内容 |

**为什么不用"文档写 SQL INSERT"（评审候选 A 单独使用）**：与项目铁律 5「严禁直接用 `sqlite3` 操作生产数据库」有张力（debug 库虽可接受，但会开一个坏先例）；且 `oauth_clients` 的列与 `client_secret_hash` 由 AS 定义，文档作者手写 SQL 极易与实现漂移。**用管理 API 就没有这个问题。**

**seed 里造 client 的具体机制（可执行，不留模糊）**：
- `scripts/seed-debug.py` 是**纯 HTTP 脚本**（实测：`POST /api/v1/auth/login|register`、`POST /api/v1/entries`，不直连 DB）⇒ 造 client 也必须走 HTTP ⇒ 需要 AS 提供一个**受管理员保护**的端点。
- **新增端点**：`POST /api/v1/admin/oauth/clients`（`require_admin`，落 `oauth/server.py`，随 **b8** 交付），body = `{client_id, client_name, redirect_uris[], grant_types[], scope}`，响应 201 + 明文 `client_secret`（`token_endpoint_auth_method="none"` 时为 null）。**幂等**：已存在同 `client_id` → 200 返回既有 client 不报错（seed 可重复跑）。
- **配套 GET**：`GET /api/v1/admin/oauth/clients`（列表，便于 P6 核对）；`DELETE /api/v1/admin/oauth/clients/{client_id}`（撤销，可选）。
- **seed 调用点**：`main()` 末尾（teams 之后、summary 之前），用 `alice` 的 token（**alice 是首个注册用户 ⇒ `is_admin=True`**，实测 `api/auth.py:58` `is_first_user` 逻辑）调上述端点；失败只 WARN 不 exit（与其他 seed 步骤一致的容错风格）。
- **不进 P1 基线**：`POST/GET/DELETE /api/v1/admin/oauth/clients` 是**运维面端点**，不属 Q13 的 58 个业务 API（56→58 的计数不变，因为它们归 Q13 的「不可授予·禁止 → `admin/*`」组下的新增项，且**不被任何 scope 授予**）。

**`client_registration` 配置的取值与影响（回应评审 B-3b 的"配置语义"要求）**：

| 取值 | debug（`make debug`） | 生产 | 对 DCR / CIMD 的影响 |
|---|---|---|---|
| `disabled`（**默认**） | 生效 | 生效 | **零 DCR**：`POST /oauth/register` 不注册（404）。client 只能经 `POST /api/v1/admin/oauth/clients` 预置 ⇒ seed 路径正是这条。`GET /.well-known/oauth-authorization-server` 的 `registration_endpoint` 字段**省略**（不指向 404 路径，避免 client 误判） |
| `dynamic` | 可显式开（`PEEKVIEW_OAUTH__CLIENT_REGISTRATION=dynamic`） | 可显式开 | 实现 RFC 7591 DCR：`POST /oauth/register` 开放。**风险**：任何人都能注册 client ⇒ 与 P1 §2.6.4/U3 的"第三方托管客户端不信任"取向冲突，故**默认关闭**且文档明示开启的前提 |
| CIMD（Client ID Metadata Document） | **本任务不实现** | 同 | P1 未要求、MCP SDK 侧也未用到；登记为独立需求（不属本任务范围，避免扩边） |

**⇒ BDD-44 变为可执行**：`make debug-seed`（造 client，不含 grant）→ 文档第 2 环的 URL → 浏览器登录 alice → 同意 → 「设置 → 已授权应用」**看到 1 条记录** → 点撤销可用。**P6 的人按文档执行后真的能看到页面有内容。**

**归属批次（`dispatch_plan` 落点）**：`POST/GET/DELETE /api/v1/admin/oauth/clients` 端点 → **b8**（AS 对外面）；`scripts/seed-debug.py` 的造 client 段 + 文档四章里的 seed 章节 → **b14**（docs/e2e 批，其 `output` 已含 `docs/process/oauth-deployment.md`；**须增 `scripts/seed-debug.py`**）。⇒ b14 的 `output` 从 3 个变 4 个，**超过单批 ≤3 的粒度基准** ⇒ 把 `scripts/measure-revocation-latency.py` 移到 **b11**（MCP 批，Node 侧改动与 Python 测量脚本无冲突，且该批 output 为 3 个 → 变为 4 个？不——移入后 b11 = 4 个）。**最终拆法见下方"批次表同步修订"**。

#### 批次表同步修订（r2，因 B-3a/B-3b 引入的改动点）

| 批次 | 原 `output` | r2 修订 | 理由 |
|---|---|---|---|
| b8 | `oauth/{server,wellknown,csrf}.py` | **不变**（3 个）——`/api/v1/admin/oauth/clients` 端点**落在 `oauth/server.py` 内**（同一模块内新增路由，不新增文件） | 保持 ≤3 |
| b13 | `SettingsView.vue` / `AuthorizedAppsTab.vue` | **+ `ConfirmDialog.vue`**（3 个） | B-3a 的 Escape 处理落点 |
| b14 | `e2e/tpv0107-auth-oauth.spec.ts` / `docs/process/oauth-deployment.md` / `scripts/measure-revocation-latency.py` | **`measure-revocation-latency.py` 移出到 b12**，换成 **`scripts/seed-debug.py`**（3 个：e2e spec / deployment doc / seed-debug.py） | B-3b 的 seed 造 client 落点；`seed-debug.py` 与文档同批才能保证"文档写的步骤"和"脚本做的动作"一致 |
| b12 | `router.ts` / `OAuthConsentView.vue` / `api/oauth.ts` | **+ `scripts/measure-revocation-latency.py` = 4 个** ⇒ **拆为 b12 + b12b**：b12 = `router.ts` / `OAuthConsentView.vue` / `api/oauth.ts`（3 个）；**b12b = `scripts/measure-revocation-latency.py`**（1 个，complexity low，无源码依赖、可与任意批并行） | 维持单批 ≤3；b12b 是纯新增测量脚本，与前端无耦合 |

⇒ **批数 14 → 15**，`parallel_limit` 需 ≥15。**注意**：这会影响 `parallel_limit` 契约值与 `tests_filter` 的分布，已在 `dispatch_plan` 中同步更新。

### 布局 checklist（布局结构维度）

- [x] **页面/组件层级结构已描述**：`SettingsView.vue` 沿用既有 `settings-page > settings-header + settings-body(nav.tab-nav + div.tab-content)` 三层；新增 tab 在 desktop `nav.tab-nav` 增一个按钮 + `div.tab-content` 增一个 `<AuthorizedAppsTab v-else-if>`；`OAuthConsentView.vue` 为独立顶层页 `oauth-consent-page > header + main > (client-name + scopes + actions)` 三段
- [x] **关键区域占位关系已描述**：已授权应用 = **主区列表**（无侧栏、无弹层）；授权确认页 = **单列居中主区**（`max-width` 复用 `--content-max` 语义，不引入新变量）；撤销动作用 `ConfirmDialog`（`alertdialog` role，`DESIGN.md:174`）作为**弹层**
- [x] **桌面与移动两档 viewport 布局均说明**（对应 P3 的 `desktop_1280x800` / `mobile_390x844` 截图）：
  - **Desktop ≥1024px**：横向 tabs（`nav.tab-nav.desktop-only`）→ 点击 `tab-authorized-apps` 切到 `div.tab-content` 内列表；列表行 = 三列文本（应用标识 / 范围 / 时间）+ 右侧撤销按钮
  - **Mobile ≤640px**：**堆叠 sections**（`div.mobile-stacked.mobile-only`），新增 `<section class="mobile-section">` 带 `<h2 class="mobile-section-title">已授权应用</h2>`；列表行**自然换行**（`flex-wrap: wrap`）而非横向滚动（对齐 `DESIGN.md:224-226` 的 Meta Tags Bar 先例），撤销按钮**始终可见**（`DESIGN.md:263`：hover-only 动作在触屏必须常显）
  - 两档均**不需要横向滚动**即可完成撤销（BDD-41 判据）

### 交互 checklist（交互行为维度）

- [x] **键盘可达性已覆盖**：tabs 沿用既有按钮语义（`<button>` + `:class="['tab-btn', {active}]"`）；列表撤销按钮为 `<button>`，Tab 顺序 = 文档顺序；授权确认页「同意/拒绝」两按钮可 Tab 到 + `Enter` 激活；`:focus-visible` 轮廓**沿用 `BaseButton` 的既有实现**（`BaseButton.vue:131` = `outline: 2px solid var(--c-accent-secondary)`，`DESIGN.md:290`：所有交互元素须有可见焦点指示）。
  **⚠️ `ConfirmDialog` 的键盘行为（r2 修正——原设计写错了，见下方「可访问性事实修正」）**：焦点入弹层**成立**（`ConfirmDialog.vue:45-50` `watch(visible)` → `nextTick()` → `cancelBtn.focus()`）；但 **`Escape` 关闭当前不存在**（源码零 `keydown`），故本任务**必须为 `ConfirmDialog` 新增 Escape 处理**（落点与影响面见下）。
- [x] **输入态变化已定义**：本任务**无自由文本输入态**（无搜索框/无表单字段）。输入态仅指**点击驱动**的谓词：`tab-authorized-apps` 点击 → `route.query.tab` 变 → 主区内容切换（BDD-40 的可观测行为：列表 2 条 → 撤销 1 条后变 1 条）；`oauth-consent-approve` 点击 → POST consent → 跳转 redirect_uri；`oauth-consent-deny` 点击 → POST deny → 不产生 grant
- [x] **反馈已覆盖**：
  - **loading**：`authorized-apps-content` 渲染骨架/spinner 直到 `listGrants` 返回
  - **error**：`listGrants` 失败 → `useToast` 错误 toast + 列表区显示重试按钮（`data-testid="authorized-apps-retry"`，r2 补 testid）
  - **empty**：`authorized-apps-empty`（"暂无授权的应用"），对应 BDD-44 明确要求非空态 ⇒ 该 testid 存在本身是 BDD-44 的反向证据
  - **disable**：撤销请求 in-flight 时 `revoke-grant-{id}` 置 disabled（防双击产生两次撤销）
- [x] **输入态变化类用例若存在**：**不存在自由输入**；点击驱动的状态变化（tabs 切换、撤销、同意/拒绝）**宣称需人工复核**（对应 P6 输入态人工复核 + BDD-44 的人工路径不得用 fixture 替代）
- [ ] **[渲染组件型可选] 手势/动作交互**：**维度不适用**——布局型任务，无旋转/缩放/拖拽/平移交互

#### 授权确认页状态表（r2 新增，回应 B-3a——原设计只有 1 个状态）

> 确认页是全任务前端风险最高的页面（外部 client 可传任意参数进来）。七态逐一定义 **触发条件 / 呈现 / 出口 / `data-testid`**，P4 不得自行取舍、P3 按此写红灯。

| # | 状态 | 触发条件 | 呈现（文案 + 可操作项） | 出口（下一步） | `data-testid` |
|---|---|---|---|---|---|
| **1** | **未登录** | 匿名态打开确认页 URL（`auth.user` 为 null） | 整页提示「请先登录后再授权应用」+ 主按钮「去登录」。**不渲染同意/拒绝按钮**（避免"可点但必失败"） | 点「去登录」→ 打开 `LoginDialog`（复用既有组件，见 §1.2「改用既有 LoginDialog」）；登录成功后就地重新拉取上下文（回到状态 5 的 loading → 正常态） | 根 `oauth-consent-page`（带 `data-consent-state="unauthenticated"`）、按钮 `oauth-consent-login` |
| **2** | **client 无效 / `redirect_uri` 不合法** | `GET /api/v1/oauth/consent-context` 返回 400/404（client 不存在、`redirect_uri` 不在白名单、`response_type` 非 `code`） | 错误页：「该应用无法被授权（原因：{服务端 message}）」。**不渲染任何同意/拒绝按钮、不显示 client 名称**（不可信输入不进 UI） | **不跳转** `redirect_uri`（不合法时跳转本身就是开放重定向）。提供「返回首页」`/` | 根（`data-consent-state="invalid-client"`）、原因文本 `oauth-consent-error`、返回 `oauth-consent-back` |
| **3** | **scope 超出可授予范围** | 请求的 `scope` 含 Q13 的「不可授予·账户」（2 项）或「不可授予·禁止」（16 项）组 | 错误页：「该应用请求的权限（{超出项列表}）不可授予」。**禁止把不可授予项渲染成可勾选项** | 「返回首页」；**不产生 grant** | 根（`data-consent-state="scope-forbidden"`）、超出项 `oauth-consent-forbidden-scopes` |
| **4** | **已授权过（重复同意）** | 同 `user × client` 已有有效（未撤销且未过期）grant | **不报错**，正常渲染确认页，但顶部信息条：「你已授权过该应用，再次同意将复用现有授权」+ 列出**新增**的 scope（若有） | 同意 → **复用/更新既有 grant 行**（不新建第二条，保证 BDD-40 的「2 条记录」计数语义）；拒绝 → 保持原 grant 不变 | 根（`data-consent-state="already-granted"`）、提示条 `oauth-consent-existing-notice` |
| **5** | **上下文加载中** | 页面挂载后 → `getConsentContext()` 未返回 | 骨架/spinner（**不渲染按钮**，避免用户点空） | 成功 → 正常态（#7 的"已登录+可同意"）；失败 → 状态 6 | 根（`data-consent-state="loading"`）、骨架 `oauth-consent-skeleton` |
| **6** | **上下文加载失败** | `getConsentContext()` 返回 5xx / 网络超时 / 非预期结构 | 错误页：「无法加载授权信息」+「重试」按钮（**文案说明发生了什么 + 该做什么**，`DESIGN.md:314`） | 「重试」→ 重新调 `getConsentContext()`（回状态 5）；连续失败不清空已输入状态（本页无输入） | 根（`data-consent-state="load-failed"`）、重试 `oauth-consent-retry` |
| **7** | **同意/拒绝 in-flight + 成功去向** | 点击「同意」或「拒绝」后等待 POST | **两按钮同时 disabled** + 当前点击的按钮显示 spinner（防双击产生双 grant）。成功文案：「已授权，正在返回应用…」/「已拒绝，正在返回应用…」 | **同意** → AS 返回 `{redirect_to}` → `window.location.assign(redirect_to)`（**用服务端给的 URL，不自拼**，避免开放重定向）；**拒绝** → 同样按 AS 给的 `redirect_to` 返回（RFC 6749 §4.1.2.1 的 `error=access_denied`）。失败（网络/5xx）→ 恢复按钮 + error toast + **停留在本页**（不跳转） | 根（`data-consent-state="submitting"` / `"approved"` / `"denied"`）、按钮保留 `oauth-consent-approve` / `oauth-consent-deny`（disabled 态）、提交错误 `oauth-consent-submit-error` |

**正常态**（供对照，非七态之一）：已登录 + 上下文有效 + scope 均可授予 ⇒ 显示 `oauth-consent-client-name` + `oauth-consent-scopes`（逐项列出）+ 同意/拒绝按钮，根带 `data-consent-state="ready"`。

**七态的可观测约定**：根元素上的 `data-consent-state` 是**唯一状态断言锚点**（E2E 用 `expect(root).toHaveAttribute('data-consent-state', '<x>')`），避免"用按钮是否存在反推状态"的脆弱写法。BDD-42 的「拒绝即不授权 / 同意即授权」落在状态 7 的两个分支上。

#### 可访问性事实修正（r2，回应 B-3a 的 Escape 断言）

**原设计写的**：「`ConfirmDialog` 打开时焦点入弹层、`Escape` 关闭」。**前半句成立，后半句与源码相反**：

| 断言 | 实测 | 结论 |
|---|---|---|
| `ConfirmDialog` 打开时焦点入弹层 | `ConfirmDialog.vue:45-50`：`watch(visible)` → `await nextTick()` → `cancelBtn.value?.focus()` | ✅ **成立** |
| `ConfirmDialog` 按 `Escape` 关闭 | `grep -n "keydown\|Escape\|escape" ConfirmDialog.vue` → **零命中**（文件 134 行）；全仓 `grep -rn escape frontend-v3/src --include=*.vue` 只命中 `LoginDialog.vue:10` 的 `@keydown.escape="close"` | ❌ **不成立**——这是我想当然写的既有事实 |

**处置（选定：新增 Escape 处理，作为本任务的一项改动）**：

- **落点**：`frontend-v3/src/components/ConfirmDialog.vue` 的 `.confirm-dialog` 元素加 `@keydown.escape="cancel"` + `tabindex="-1"`（或在 `cancelBtn` 上加 `@keydown.escape`）。同时补 **Escape 与 `cancel` 语义一致**（都发 `cancel` 事件、都关闭）。
- **影响面（必须登记，评审 W-3 点名）**：`ConfirmDialog` 有 **8 个消费点**（实测 `grep -rln ConfirmDialog frontend-v3/src --include=*.vue`）：`VisibilityMenu.vue` / `EntryDetailDialogs.vue` / `ApiKeySettingsTab.vue` / `UserManagerTab.vue` / `TeamsView.vue` / `StarManageView.vue` / `EntryListView.vue` / `ApiKeyListView.vue`。加 Escape 是**纯增量**（原本无该行为 + 浏览器默认无副作用），不改任何 props/emits ⇒ **8 个消费点无需改动**，但 P5 须跑 `make test-frontend`（1531 项）确认无回归。
- **归属批次**：放 **b13**（`SettingsView` / `AuthorizedAppsTab` 批——撤销确认弹窗的第一次使用在此），`output` 增 `frontend-v3/src/components/ConfirmDialog.vue`；**该文件因此从"不改什么"变为"改什么"**，已同步更新 §1.2。
- **不在本次修的相邻缺陷（明确登记，避免 P4 顺手扩大）**：`ConfirmDialog` **关闭后不还原焦点**（`visible=false` 后无 focus 逻辑）、**无焦点陷阱**（只有初始 focus，`alertdialog` + `aria-modal` 语义要求不逃出弹层）。二者是既有缺陷、影响面覆盖 8 个消费点，修它们属独立任务。P4 **不得**在本任务顺手实现焦点陷阱。



### 视觉 checklist（视觉呈现维度）

> **视觉契约（单源定义见 `verifier.md`）**：视觉呈现维度的断言以**可表达子集**的五类 DOM 度量（宽度 / 高度 / 对齐 / 重叠 / 溢出）表达，不收主观视觉（美观/协调）——后者归 P6 截图人工复核。

#### 三维度的 ≥2 候选与权衡（r2 新增，回应 design-review W-1 / §6.1）

角色定义要求「布局/视觉/交互方案须给出 **≥2 候选 + 权衡说明**」。首轮 3 个候选全是架构级（「本方案候选数 3」），UI 节**零候选**。补齐：

| 维度 | 候选 | 优点 | 缺点 | 裁决 |
|---|---|---|---|---|
| **布局**（列表呈现形态） | ① **卡片列表**（照 `ApiKeySettingsTab.vue` 的 `.key-card` 行内三列 + 右侧按钮） | 与既有 Settings 三个 tab 视觉一致；无新样式变体 | 每条占纵向空间较多 | **选 ①** |
| | ② **表格**（照 `TableView.vue`，可排序） | 字段多时可排序 | 移动端塌陷成本高（`TableView` 的响应式要额外覆盖）；与 Settings 其余 tab 风格不一致 | 排除 |
| | ③ **无边框行列表**（照 `EntryListRow`） | 最紧凑 | 与 Settings 内的 API Keys / 用户管理两处的卡片风不一致 | 排除 |
| **交互**（撤销的确认方式） | ① **`ConfirmDialog` 弹层**（设计已选） | 最标准；与 8 处既有用法一致；`alertdialog` 语义正确 | 桌面多一步 | **选 ①** |
| | ② **行内二次确认**（按钮变"确认撤销？"再点一次） | 步数最少 | 误触风险高（破坏性动作）；`DESIGN.md:314` 要求"描述发生了什么 + 该做什么"，行内放不下完整文案 | 排除 |
| | ③ **`useToast` + 5s 撤销窗口**（先撤后可 undo） | 移动端步数最少 | **需要后端支持"恢复 grant"**（本任务没有这个 API）；会引入"撤销后 5s 内仍有效"的语义窗口，与 BDD-20「撤销即时生效」冲突 | **排除（理由明确：与 BDD-20 冲突）** |
| **视觉**（移动端列表行结构） | ① **`flex-wrap: wrap` 换行**（设计已选） | 与 `DESIGN.md:224-226` 的 Meta Tags Bar 先例一致 | 列宽不可控 | **选 ①** |
| | ② **`grid` 两行布局**（第一行标识+按钮、第二行 scope+时间） | 更可控、两档视口表现一致 | 需定死列宽，窄屏（360px）下有溢出风险，须额外断言 | 排除 |
| | ③ **`overflow-x: auto` 横滚** | 一行放下全部字段 | 明确排除（`DESIGN.md:224-226` 反对横向滚动；BDD-41 要求无横向滚动） | 排除 |

#### 视觉契约的可量化断言（r2 修正——首轮 4 条里 2 条在真实环境恒 FAIL）

| 维度 | 断言（**r2 修正后**） | 首轮写的（为什么不行） |
|---|---|---|
| **溢出** | `document.documentElement.scrollWidth <= document.documentElement.clientWidth`（**处处成立、与设备无关**） | `mobile 390x844` 下 `scrollWidth <= 390` —— Playwright 的 `Pixel 5` 视口是 **393×727**（`playwright.config.ts:29-33` 的 `Mobile Chrome` project 就是它）⇒ 在 393px 视口断言 `<= 390` **恒 FAIL**；且内容不溢出时 `scrollWidth` 通常等于 `clientWidth`（393），不是 390 |
| **宽度** | `authorized-apps-content` 的 `el.scrollWidth <= el.clientWidth`（元素自身不溢出） | `width <= viewport width` —— "viewport width" **不是 DOM 可取值**。项目已有正确范式：`tpv0104-mobile-bar-widths.spec.ts:57-58` 用 `scrollWidth <= clientWidth` |
| **高度** | `revoke-grant-{id}` 的 `getBoundingClientRect().height >= 44`（触摸目标，`DESIGN.md:270`） | 同（但**必须配 W-10 的 min-height 覆盖**，否则 `BaseButton` 默认 40px / small 34px ⇒ 恒 FAIL，见下） |
| **对齐** | `oauth-consent-approve` 与 `oauth-consent-deny` **同一父容器**（结构断言）+ `Math.abs(a.top - b.top) <= 1` **且设计声明 `align-items: flex-start`** | 只写"`top` 差值 `< 1px`"——两按钮在同 flex row 且 `align-items: center` 时高度不同会使 `top` 不同 ⇒ 该断言**会 FAIL** |
| **重叠**（首轮缺失，本次补） | `oauth-consent-scopes` 与 `oauth-consent-client-name` 的 `getBoundingClientRect()` 不相交（`a.bottom <= b.top \|\| b.bottom <= a.top`） | 首轮只写了宽度/高度/对齐三类，五类里缺"重叠"与"纵向溢出" |

- **视口锚定**（r2 明确）：移动档用 **Pixel 5 = 393×727**（既有 project）**或**显式 `setViewportSize({width:390,height:844})`（`tpv0104` 的先例：`test.use({ viewport: { width, height: 844 } })`）。**最小支持宽度钉为 360px**（TPV0104 先例），BDD-41 写的"≤480px"作为上限档、393 为实际测量档、360 为下限守护档——三档关系在设计中写明，不再互不引用。

#### 颜色 / 对比度（r2 修正：实测不达 AA 的两处必须诚实登记，不得声称达标）

**token 引用修正**：

| 首轮写法 | 实测 | r2 修正 |
|---|---|---|
| `max-width` 复用 `--content-max` 语义，**不引入新变量** | `grep -rn content-max frontend-v3/src`（`*.css`/`*.vue`）→ **零命中** ⇒ 该 token **不存在** | 改为「照 `SettingsView.vue:140` 用 **裸值 `max-width: 800px`**」（与既有页面一致）；**删去"不引入新变量"的声称** |
| `:focus-visible` 轮廓复用 `--c-accent` | `BaseButton.vue:132` 是 `outline: 2px solid var(--c-accent-secondary)` | 改为 `--c-accent-secondary`；并说明项目的 `:focus-visible` 是**逐组件手写**（`layout.css` 6 处 + 各 `.vue` 十余处）、**无全局兜底** ⇒ 新增元素必须显式写（用 `BaseButton` 则自动有） |

**对比度实测（本轮用 WCAG 2.x 相对亮度公式本地重算，与 design-review 数值一致）**：

| 前景 / 背景 | 比值 | AA（4.5，正文/小字） | 处置 |
|---|---|---|---|
| `--c-text-tertiary` `#6a7682` on `--c-surface` `#121822`（dark 元信息 12px） | **3.84** | ❌ 不达标 | **改用 `--c-text-secondary`**（7.26 ✓） |
| `--c-text-tertiary` `#8c959f` on `#ffffff`（light 元信息 12px） | **3.04** | ❌ 不达标 | 同上改用 secondary（5.25 ✓） |
| 白字 on `--c-error` `#ff7b72`（dark，`BaseButton` **danger** 变体） | **2.52** | ❌ 不达标（14px/600 非大字号） | **登记为已知偏离**：这是 `BaseButton` danger 变体的**既有**缺陷（非本任务引入）。撤销按钮**改用 `secondary` 变体 + `--c-error` 文字色**（`#ff7b72` on `--c-surface` = **7.71** ✓），既避开 2.52 又不新增变体（`DESIGN.md:154`） |
| `--c-text-secondary` `#9aa7b4` on `#121822`（dark） | 7.26 | ✅ | — |
| `--c-text-secondary` `#656d76` on `#ffffff`（light） | 5.25 | ✅ | — |
| `--c-text` `#e9eef4` on `#121822` | 15.26 | ✅ | — |

⇒ **首轮"正文对比度 ≥4.5:1 达标"的声称已删除**（它与"元信息用 `--c-text-tertiary`"互相矛盾）。现在：元信息用 secondary（实测达标）、撤销按钮走 secondary+红字（实测 7.71 达标）、danger 变体的 2.52 作为**既有偏离**单列登记、**不作达标声称**。

#### 字体层级与间距（r2 锚点到具体档位，消除"按设计系统实现"式空话）

| 元素 | 首轮写法 | r2 锚定（`DESIGN.md:83-97` 的 Type Scale） | 间距 |
|---|---|---|---|
| 应用标识（`authorized-app-{id}-name`） | "用既有 type scale"（**未指哪一档**） | **Card Title**（18 / 600） | 行内 gap `var(--space-2)` |
| 授权范围（`-scope`） | 同上 | **Body**（14 / 400）+ `--c-text-secondary` | — |
| 授权时间（`-created`） | 同上 | **Meta**（12 / mono）+ `--c-text-secondary`，用 `TimeDisplay.vue` + `useRelativeTime`（`DESIGN.md:309-311`：近期用相对时间、较早用绝对日期 ⇒ **必须分档**，不是"随便 format 一下"） | 列表行之间 `var(--space-3)` |
| 移动端分区标题 | 沿用 `.mobile-section-title` | ✅ 对得上 `SettingsView.vue:178-183`（`var(--font-lg)` + 600） | — |
| 桌面 tab 文案 | **未定义** | **"Authorized Apps"**（与既有 Profile / Security / API Keys 的英文风格一致；避免 `DESIGN.md:301-307` 术语表禁止的 "Credentials/Tokens"。移动端 section 标题用中文"已授权应用"——与既有 `user-manager` 的中文标题同风格，项目本就混排） | — |

> **与既有实现的一致性风险（诚实登记）**：`SettingsView.vue` 自身有一堆裸值（`font-size: 20px` `:120`、`max-width: 800px` `:140`、`transition: color 0.15s` `:162`）。本设计说"不写裸 px"的**参照物本身是裸的** ⇒ 处置：**新代码优先用 token；若必须与相邻既有元素对齐，照抄其裸值并在 PR 注明"与既有保持一致"**。不为此改造既有文件（超范围）。

#### 组件一致性（r2 补齐选型与冲突裁决）

| 组件 | 用在哪 | 关键裁决 |
|---|---|---|
| `EmptyState.vue` | 「已授权应用」空态 | **必须用**（`ApiKeySettingsTab.vue:13` / `UserManagerTab.vue:16` 都在用，是 Settings 空态标准件）。用裸 `<div>` 会与另两个 tab 不一致 |
| `TimeDisplay.vue` + `useRelativeTime.ts` | 授权时间 | **必须用**（`DESIGN.md:309-311` 的日期分档规则已由它实现 absolute/full/tooltip 三件套） |
| `BaseBadge` | scope 展示 | **不用**——`BaseBadge` 的 `status` 变体只有 `public/private/shared/archived/expired/disabled/admin/team`（实测 `BaseBadge.vue:7`），**无 scope 类变体**；用它会触发 `DESIGN.md:154`「No new variants without design review」⇒ **scope 用纯文本 + `·` 分隔符**（`read · write`） |
| `BaseButton` | 同意/拒绝/撤销/重试 | 四变体不新增 ✅；**撤销用 `secondary` + `--c-error` 文字**（见上方对比度修正）；`disabled` 呈现是 `opacity: 0.5` + `cursor: not-allowed`（`BaseButton.vue:127-130`），可接受 |
| `ConfirmDialog` | 撤销确认 | `variant` 传 **`'destructive'`**（`ConfirmDialog.vue:34` 只接受 `destructive`/`primary`）；title/message/confirmLabel 文案按 `DESIGN.md:314` 写"描述发生了什么 + 该做什么"。**新增 Escape 处理**（见「可访问性事实修正」） |
| `useToast` | 撤销/同意失败提示 | ⚠️ **登记既有偏离**：`useToast.ts:17-19` 的 `setTimeout` 是**硬编码 3000ms 无条件自动消失**，而 `DESIGN.md:178` 说「error toasts stay until manually dismissed」⇒ **composable 不满足规范**。处置：本任务**不改 `useToast`**（会影响全站 toast），错误提示同时用 toast + **页面内可见错误区**（`authorized-apps-retry` / `oauth-consent-submit-error`），保证关键错误不会 3s 后消失。**首轮"错误 toast 驻留至手动关闭"的声称已删除** |
| 图标 | 全站 | Lucide `lucide-vue-next` 1.5-2px 线稿（`DESIGN.md:237-238`） |
| 圆角 / 阴影 | 全站 | 复用 `--radius-sm/md/lg`、`--shadow-sm/md`（不新增）；具体值：卡片 `--radius-md` + `--shadow-sm` |

#### 触摸目标 44px 与 `BaseButton` 的硬冲突（r2 裁决，W-10）

**冲突**：`DESIGN.md:270` 要求触摸目标 ≥44px，而 `BaseButton.vue:72-79` 实测 `.btn-default { height: 40px }` / `.btn-small { height: 34px }` ⇒ **两个变体都 < 44px**。`ApiKeySettingsTab.vue:36` 用的正是 `size="small"`（34px）。⇒ 若照"引用规范就自动成立"写，`revoke-grant-{id}` 的 `height >= 44` 断言**恒 FAIL**。

**裁决：给撤销按钮单独写 `min-height: 44px`，不改 `BaseButton`**。理由：
- 改 `BaseButton` 的移动端 `min-height` 会**影响全站所有按钮**（回归面 = 所有页面的 visual 布局），风险与收益不成比例；
- 项目**已有大量单点覆盖先例**（实测 `min-height: 44px`：`layout.css:455`、`TableView.vue:383/429`、`VisibilityMenu.vue:425`、`StarToggle.vue:131`、`PublishResultPanel.vue:120`）⇒ 这是**既有公认做法**，不是特例；
- 落点：`AuthorizedAppsTab.vue` 的 `.revoke-btn { min-height: 44px }`（仅移动档 `@media (max-width: 640px)` 生效，桌面保持 40px 的视觉密度）。

#### 双套渲染导致的 `data-testid` 重复（r2 新增，W-7）

`SettingsView.vue` 的 desktop 与 mobile 是**两棵同时存在于 DOM 的子树**（`display:none` 隐藏，**不是 `v-if`**；见 `:26` `div.tab-content.desktop-only` 与 `:33` `div.mobile-stacked.mobile-only`）⇒ `AuthorizedAppsTab` 被渲染**两次**，同名 testid 在 DOM 中出现 **2 个** ⇒ `page.locator('[data-testid=...]')` 命中 2 个，Playwright strict mode 报错，`toBeVisible()` 在隐藏的那个上失败。

**必须按 `.desktop-only` / `.mobile-only` 作用域定位**（项目已有范式：`admin.spec.ts:82-83` 的 `scopeOf()` + `:276` 的 `.desktop-only [data-testid="user-manager-content"]`；`t080-admin-route-guard.test.ts:143` 用 `.mobile-stacked [data-testid=...]`）。§4.3 的 testid 清单已加「作用域」列。

#### 撤销的失败回滚策略（r2 裁决，W-11）

首轮只写"in-flight 时置 disabled"，**没写失败后怎么办**。裁决：**悲观更新**（不做乐观删除）。理由：撤销是破坏性动作，乐观删除后失败要"把行插回来"，会产生看起来像"新授权"的视觉抖动；而悲观更新的延迟（一次 XHR）在低频场景上不可感知。具体：`revokingId` 置 in-flight → 成功则从本地列表 `filter` 掉该条 + success toast；失败则**按钮恢复可点 + 行保持原样** + error toast + 行内错误文案。

### 渲染正确性 / 动效时序 checklist

- **维度不适用**：`layout` 形态，无渲染管线/投影/坐标系/画布，也无帧序列与动画关键帧。仅复用既有 CSS 过渡 token（`--transition-fast: 150ms` 颜色/边框，`DESIGN.md:246`）做 tab 切换与 toast 出入，不构成需要量化断言的动效时序。

---

## 8. 批次设计与派发编排（`dispatch_plan`）

`mode: static-batch` / `parallel_limit: 15` / **15 批**。批切分按**判据二（Vertical Slice）** 优先按业务能力切；每批产出文件 ≤3（遵守任务粒度基准，故批次数多于"域"数）。**r2 相对首轮 14 批新增 `b12b-revocation-metrics`**（原因见 UI 设计「批次表同步修订」：b14 需收 `scripts/seed-debug.py` 以承载 B-3b 的 seed 造 client，为维持单批 ≤3 而把测量脚本独立成批）。

| 批 `id` | 交付能力（回答"交付了什么"） | complexity | 依赖 |
|---|---|---|---|
| `b1-credential-typing` | 任一凭证能被无歧义识别为唯一类型，判别失败即匿名不降级 | medium | 无 |
| `b2-grant-protocol-l2` | L2 有唯一实现：`credential_limit()` + `Grant` 协议（含 share adapter）；**58×6 对照表落文档** | medium | b1 |
| `b3-access-decision-core` | `decide()` = L3∧L2∧L4 的唯一实现（含 I1–I3 + admin 位置） | high | b1, b2 |
| `b4-converge-entry` | entry 域全部访问判定走 `decide()`（含 `can_read_entry`、delete 三连判、`?share=` 分支） | high | b3 |
| `b5-converge-files-share` | 文件下载域 + share 域判定走 `decide()`（含 `files.py:473` 直接调用） | high | b3 |
| `b6-converge-team-apikey` | team 域 + apikey 域判定走 `decide()`；`ApiKey.scopes` 有消费方 | medium | b3 |
| `b7-oauth-core` | AS 协议核心可用：Starlette 适配层 + grant + 有状态 token store | high | b3 |
| `b8-oauth-surface` | AS 对外面完成：授权/令牌/撤销端点 + `.well-known` + CSRF + **admin client 管理端点**（`/api/v1/admin/oauth/clients`，B-3b 的 seed 前置） | high | b7 |
| `b9-schema-config` | 三表 + `ApiKey.scopes` 幂等迁移；`PeekOAuth` 配置（默认关闭） | medium | 无（并行安全） |
| `b10-main-wiring` | `create_app` 条件装配 + 中间件放行面 + `.well-known` 排序 + `FRONTEND_ROUTES` | medium | b8, b9 |
| `b11-mcp` | MCP 侧判别与后端一致，且不再透传客户端凭证 | medium | b3 |
| `b12-frontend-consent` | 授权确认页可用：同意→有 grant / 拒绝→无 grant；**七态（B-3a）全部可观测** | high | b8, b10 |
| `b12b-revocation-metrics` | 撤销延迟测量脚本可执行并输出四类撤销的「方法/实测值/环境」三字段（BDD-21） | low | 无（可与任意批并行） |
| `b13-frontend-settings` | 「已授权应用」可查看并撤销（桌面 tabs + 移动堆叠）；**`ConfirmDialog` 取得 Escape 关闭能力**（B-3a） | high | b9, b10 |
| `b14-e2e-docs` | 端到端 spec 全绿 + 部署文档四章 + **`seed-debug.py` 造首个 OAuth client**（B-3b，使 BDD-44 可执行） | medium | b11, b12, b13, **b8**（需 admin client 端点） |

**串并行说明**（诚实标注，不粉饰）：真实依赖是一条**主干串行链**
`b1 → b2 → b3 → {b4, b5, b6} → b7 → b8 → b10 → {b12, b13} → b14`，
其中 `b9`（schema/config，无源码依赖）与 `b11`（Node 侧）**可在主干任一点并行**；`b12b`（测量脚本）**完全无依赖、任意点可放**。
`parallel_limit: 15` 是**契约上限值**（批数 ≤ limit 才能过 gate），**不表示 15 批会并行跑**。
主 Agent 应按依赖链推进；可安全并行的窗口只有 4 个：① b9 与主干全程 ② b11 与 b4/b5/b6 ③ b12 与 b13（无交叉文件）④ b12b 与任意批。
**b14 的前置增加 b8**（它的 seed 段要调 b8 交付的 `/api/v1/admin/oauth/clients`）。

**批边界对齐影响面梳理的文件分组**（自查项：同一文件不跨批被改两轮）：
- `auth.py` / `api/_shared.py` → 只在 **b1**
- `security/grant_model.py` / `security/credential_limit.py` / `docs/architecture/authz-model.md` → 只在 **b2**
- `security/{user_permission,resource_policy,access_decision}.py` → 只在 **b3**
- `services/entry_service.py` + `api/entries.py` → 只在 **b4**
- `api/files.py` + `services/share_service.py` → 只在 **b5**
- `services/team_service.py` + `services/apikey_service.py` + `api/apikeys.py` → 只在 **b6**（3 个文件，符合 ≤3）
- `oauth/{starlette_adapter,grants,store}.py` → 只在 **b7**；`oauth/{server,wellknown,csrf}.py` → 只在 **b8**
- `models.py` / `database.py` / `config.py` → 只在 **b9**
- `main.py` + `api/auth.py` → 只在 **b10**（2 个文件，符合 ≤3；`main.py` 仍单批独占）
- `packages/mcp-server/src/*` → 只在 **b11**
- `router.ts` / `OAuthConsentView.vue` / `api/oauth.ts` → **b12**；`SettingsView.vue` / `AuthorizedAppsTab.vue` / **`ConfirmDialog.vue`** → **b13**（文件级不交叉，测试文件同在 b14）；`scripts/measure-revocation-latency.py` → **b12b**；`scripts/seed-debug.py` / `docs/process/oauth-deployment.md` → **b14**（同一批，保证文档写的步骤与脚本做的动作一致）
- **跨批共享件（只读消费，不改第二次）**：`Credential`（b1 定义）、`Decision`（b3 定义）
  → 主 Agent 在 b3 返回后**一次性核对类型稳定性**，后续批只消费
- **测试文件归属**：`tests/test_tpv0107_*.py` 由对应批**与其实现同批**创建（P3 红灯批先写好全部红灯，各批转绿）
- **跨批共享测试文件的 owner（r2 新增，回应 eng-review N2）**：下表 3 个**既有**测试文件被 2 个批的 `tests_filter` 同时引用。为避免"b4 改了基线、b5 再跑时结果已漂移"，按「**唯一 owner 负责改，其余批只读跑**」登记：

  | 测试文件 | 出现在 | **唯一修改 owner** | 其余批的角色 | 冲突风险与处置 |
  |---|---|---|---|---|
  | `tests/test_share_team.py` | b4、b5 | **b4**（R4/Q16 要求把 admin 用例改为 404） | **b5 只读跑** | b5 的 filter 已同时移除该文件（见下方 B3 修复），故实际不再共享 |
  | `tests/test_team_visibility.py` | b4、b6 | **b6**（team 域判定收敛批） | **b4 只读跑** | b4 必须在 b6 之前完成（依赖链已保证）；若 b4 跑时它仍全绿则 b6 交付后应仍全绿 |
  | `tests/test_share_security.py` | b5（b4 不含） | **b5** | — | 无共享 |
  | `tests/test_tpv0107_wellknown.py` | b8、b10 | **b8**（它创建该文件） | **b10 只读跑**（`.well-known` 路由排序在 b10 装配后才有意义） | b10 必须在 b8 之后（依赖链已保证） |
  | `tests/test_tpv0107_access_decision.py` | b3（b12b **已移除该 filter**） | **b3** | — | b12b 只产出测量脚本、无对应单测 ⇒ 其 `tests_filter` 已删（该键可选，缺省不产生批级证据、不阻断） |

  ⇒ **执行约定**：b4 交付后主 Agent 须确认 `test_share_team.py` 的 admin 用例已按 R4 更新；b6 交付后须复跑 b4 的 filter 一次（回归确认 b4 未被 b6 的改动破坏）。
- **资源密集型批次判定**：`b4`/`b5`（pytest 全量子集）、`b12`/`b13`/`b14`（Playwright）、`b11`（npm）属资源密集型 ⇒ **默认串行**，不与其它批并行
- **本任务不新增/改名 `agate/scripts/` 下文件** ⇒ 「新增脚本登记面」的 CHECK 9 / SG.6 / CHECK 10 三项**均不触发**（`scripts/measure-revocation-latency.py` 落在项目 `scripts/`，且 `scripts/` 不在 `make lint` 扫描面 —— P1-review WARNING-新2）
- **架构适应度检查**：**有**（`gate_commands.P5` 内的 `tests/test_tpv0107_fitness.py`：分层边界 + 判别函数全局唯一 + `auth.py` 无 AS 代码），满足"该维度存在"
- **`tests_filter` 引用文件的存在性（r3 重算，修 N9 的口径错）**：15 批共引用 **21 个不同的 backend 测试文件**（另有 4 批走 `make debug-test` 的同一 E2E spec、1 批走 `npm run test:unit`；`b12b` 无 `tests_filter`）。**本数字由脚本从 frontmatter 的 `dispatch_plan` 机械解析得出**（`backend/.venv/bin/python -c "…json.loads(dispatch_plan)…"`，解析代码见 `.agate-tmp/p2-arch-r3/verify_spec_derived.py` 的同类实现），不是手数：
  - **已存在 13 个**：`test_admin_perm.py` / `test_apikey.py` / `test_content_negotiation.py` / `test_entry_file_order.py` / `test_entry_lifecycle.py` / `test_file_service.py` / `test_migration.py` / `test_raw_api.py` / `test_share_access.py` / `test_share_security.py` / `test_share_team.py` / `test_t082_dedup.py` / `test_team_visibility.py`
    —— 前一轮自报「已存在 9 个」**漏算了 b5 新增的 4 个**（`test_file_service.py` / `test_entry_file_order.py` / `test_raw_api.py` / `test_share_access.py`）。这是口径错，不影响结论（8 个待建的都是 `test_tpv0107_*`）。
  - **待 P3/E5 创建 8 个**（**符合预期，不是缺陷**）：`test_tpv0107_credential.py`（b1）/ `_grant_protocol.py`（b2）/ `_access_decision.py` + `_fitness.py`（b3）/ `_oauth_as.py`（b7）/ `_oauth_lifecycle.py` + `_csrf.py` + `_wellknown.py`（b8、b10）。这些是本任务的新红灯文件，P3 红灯批创建 ⇒ 批级 filter 在 b1 交付后才有意义。
  - **原 B3 病灶（已修）**：`test_files_api.py` **不存在且不应存在**，已从 b5 移除。
  - **E2E spec**：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 尚不存在（b14 创建，符合预期）；现有 `frontend-v3/e2e/` 为 **45 个 `*.spec.ts`**（+ `evidences/` 目录）。

**Tracer Bullet（判据一）**：关键路径 =「凭证 → `decide` → 资源响应」。故 **b4 的首个提交**应为该路径的最小打通，测试为**冒烟级**（`GET /entries/{私有 slug}` 三态：owner 200 / 非 owner 404 / admin 对非成员 team entry 404），而非 b4 的完整判定矩阵。目的：在铺开其余收敛前先确认"管道确实通"。

**证据日志 `expected_red` 声明**：b4 的 `tests_filter` 含 `tests/test_share_team.py`，其中 `test_bdd_11_owner_and_admin_create_share_for_team_entry` 按 Q16 裁决**预期变红**（admin 对非成员 team entry 建 share 应 404）。运行者在 `P4-evidence/b4-converge-entry.log` 的 `expected_red` 键声明该用例与理由（涉及 BDD-32 核心设计目标），**b4 交付时该红灯应转绿**（测试与实现同批更新）。

#### b5 的 `tests_filter` 修订记录（r2，回应 eng-review B3）

| 项 | 修订前（md5 `aacb42be`） | 修订后（本轮） |
|---|---|---|
| b5 filter | `tests/test_files_api.py tests/test_share_security.py tests/test_share_team.py` | `tests/test_file_service.py tests/test_entry_file_order.py tests/test_raw_api.py tests/test_share_access.py tests/test_share_security.py` |
| 问题 | `test_files_api.py` **不存在** ⇒ pytest `ERROR: file or directory not found` **exit 4**（用法错误，与"测试失败 exit 1"语义不同，P4 会误判为实现 bug）；且 b5 无论实现对错都 exit 4 ⇒ 该批**实质无门禁** | 5 个文件全部实测存在且 `--co` 可收集；实跑 **exit 0**（70 项全绿） |
| 覆盖面对齐 | — | 新集合覆盖 b5 的两个改动域：**files 域**（`test_file_service` 32 项 + `test_entry_file_order` 4 项 + `test_raw_api` 13 项，对应 `api/files.py` 的 `resolve_entry_raw` / `files.py:473` 直接调用 / 复合 L4 块）与 **share 域**（`test_share_access` 13 项 + `test_share_security` 6 项，对应 `share_service.py` 的 `create_share` 三处 L4） |
| 顺带解决 N2 的一半 | `test_share_team.py` 同时在 b4/b5 | **已从 b5 移除** ⇒ 该文件的唯一 owner 是 b4，不再跨批共享 |

---

*P2-design.md 结束。以下为脚本写入的机器字段块。*
gate_commands:
  P3: "make test-quick"
  P5: "make test-quick"
  P5_timeout_seconds: 300
  P5_frontend: "make test-frontend"
  P5_frontend_timeout_seconds: 180
  P5_mcp: "make test-mcp-unit"
  P5_mcp_timeout_seconds: 180
  P5_e2e: "E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test"
  P5_e2e_timeout_seconds: 900
  P5_lint: "make lint"
  P5_lint_timeout_seconds: 120
  P5_typecheck: "make typecheck"
  P5_typecheck_timeout_seconds: 180
  project_module: "peekview"
env_constraints:
  debug_env: "make debug（127.0.0.1:8888，数据隔离 /tmp/peekview-debug/）；后端测试 make test-quick；前端 make test-frontend；MCP make test-mcp-unit；E2E 需先 make debug-start 再 E2E_SPEC=... make debug-test"
  isolation_check: "P5 gate 用 make debug-verify-isolation 验证数据隔离（依赖 :8080 在线；不在线时用 sqlite3 /tmp/peekview-debug/peekview.db \"SELECT COUNT(*) FROM entries\" 手动比对）；本轮 P2 全部实测用 backend/.venv/bin/python + PEEKVIEW_DEBUG_MODE=1 + 显式 PEEKVIEW_STORAGE__DATA_DIR/DB_PATH 指向 .agate-tmp/p2-arch/，零生产接触"
  oauth_test_matrix: "BDD-16/17/18 与 BDD-2 的 delete 列必须在「PEEKVIEW_SERVER__API_KEY 未设」与「已设」两种配置下分别验收（P1 §1.6 实测：未设→200 text/html + 404 Entry not found；已设→中间件层 401，端点不被调用）。只在未设 master key 的 debug 实例上验收会得到假阳性"
  known_traps:
    - "设任一 PEEKVIEW_AUTH__* env 会使 PeekConfig.__init__（config.py:436-440）跳过 debug 的 captcha 关闭默认值 → 第二个起注册 401 CAPTCHA_REQUIRED。验证脚本必须显式 PEEKVIEW_AUTH__CAPTCHA_ENABLED=0"
    - "PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0 必须在 48 格矩阵类探针中显式设置：同一分钟 >60 次写请求会撞 429，与权限拒绝不可区分"
    - "E2E 的 playwright.config.ts 刻意不配 webServer（防 vite :5173 代理到 :8080 生产）；必须 make debug-start 后再跑"
    - "跨调用保活：:8888 服务存活跟随起它的那条调用，须挂在持续 running 的后台 job 下托底（项目 AGENTS.md）"
  absolute_prohibitions: "严禁触碰 :8080 生产服务 / ~/.peekview/ / pipx 安装；严禁 uvicorn 直接启动；严禁 pip3 install --break-system-packages；严禁用 CLI 创建测试 entry"

minimal_validation:
  assumption: "本方案的三项关键前提：① .well-known 路由注册点决定是否被 SPA catch-all 吞掉、且与 Accept 有关 ② PEEKVIEW_SERVER__API_KEY 已设时中间件会在端点前 401 .well-known ③ EntryShare 的『无 scope 却放行』与 admin 的『短路 L4』都是现状事实（Q14/Q16 的裁决依据）"
  method: "5 组隔离探针（全部在 .agate-tmp/p2-arch/，PEEKVIEW_DEBUG_MODE=1 + 显式 PEEKVIEW_STORAGE__*，用 backend/.venv/bin/python + httpx ASGITransport，零生产接触）：probe_wellknown2.py（路由注册点 × 3 Accept × master key 两态）、probe_semantics2.py（Q14 share 路径 / Q16 can_read_entry / Q1 cookie 判别 / Q8 跨源请求 / Q2 登出后旧 JWT）、Q2 延迟度量、Q16 admin-team 全操作矩阵、内存 sqlite 的 BDD-28 双分支对照"
  result: "confirmed"
  note: |
    MV-A（路由注册点，决定性）：注册在 _setup_static_files(app) 之前 → 三种 Accept（*/*、application/json、text/html）全 200 application/json；
           注册在其之后 → */* = 200 text/html、application/json = 404 Entry not found。⇒ BDD-16/17/18/19 的机制已实证，非推演。
    MV-B（中间件）：PEEKVIEW_SERVER__API_KEY 已设时，未带凭证的 .well-known 三种 Accept 全 401 UNAUTHORIZED（端点未被调用）；
           带 master key 的 Authorization → 200 application/json。⇒ 设计必须同时改路由顺序与中间件放行面，只改路由不够。
    MV-C（Q14）：anon 干净 cookie jar 读私有 entry = 404（基正确）；POST /shares = 201 得 ?share= token；
           ?share=<token> = 200；同 jar 不带 token 仅靠 share cookie = 200。DB 行 revoked_at=None / view_count=1（有状态自增）。⇒ 六项 Grant 特征与"放行"均实证。
    MV-D（Q16）：can_read_entry(private+team_id=9, user_id=2 非成员, is_admin=True) = True（team 关系未被查询）；
           HTTP 层 admin(carol, 非 t1 成员) 对 bob 的 team entry：read 200 / download 200 / patch 200 / share 201 / DELETE 200 且 owner 复读 404（真删）。⇒ admin 是现状的 L4 无条件旁路。
    MV-E（Q1）：Cookie: peekview_token=<垃圾串> → /auth/me 401；Bearer not.a.jwt.at.all（3 段）→ 401。⇒ "判别失败不降级"现状已成立，BDD-10 是保持性质而非新增能力。
    MV-F（Q8）：跨源 PATCH（Origin: https://evil.example + 受害者 peekview_token Cookie）→ 200 成功改数据；同源对照亦 200。⇒ 现状零服务端跨源校验，BDD-45 的反向对照在现状下退化为恒成功，校验点必须新建。
    MV-G（Q2）：登出后旧 JWT 仍 200（登出不吊销，复现 P1 §1.5 U11）。延迟度量：/auth/me via JWT = 1.51 ms/req（含 1 次 users 行查询）、via pv_ = 1.53 ms/req（含 1 次 api_keys 行 + SHA256）。
           ⇒ 既有两条凭证路径本就每请求查库，OAuth 走"每请求查 as_token 行"是同量级成本，不是新增架构代价。
    MV-4（BDD-28 双分支，内存 sqlite）：AS 表建 FK（NO ACTION）→ DELETE users 被 IntegrityError 阻塞（P1-review WARNING-新4 指出的互斥真实存在）；
           AS 表不建 FK、user_id 为普通整数列 → DELETE users 成功且 AS 行留存（两条断言同时成立）。
           ⇒ 裁决：AS 三表 user_id 不建外键，天然满足 D1 含义 3「状态可分离」。
    MV-5（E2E 基建）：frontend-v3/e2e/ 46 spec 无 auth/oauth 类；playwright.config.ts 刻意无 webServer、双 project（Desktop Chrome + Pixel 5）；
           scripts/run-e2e-tests.sh:78 支持 E2E_SPEC 单 spec 与 E2E_TIMEOUT（默认 600s）。⇒ P5_e2e 用 E2E_SPEC 只跑新增 spec + 900s 档位。
    依赖事实（pip download authlib==1.9.10 --no-deps 解包 + 纯 venv 导入）：AS 集成层只有 flask_oauth2(165 行)/django_oauth2(122 行)，无 starlette_oauth2/fastapi_oauth2；
           rfc6749/authorization_server.py 的 import 中 flask/django 各 0 次；无 Flask 的 venv 下 AuthorizationServer/ResourceProtector/grants 全部 import 成功；
           AuthorizationServer 提供 register_grant/register_token_generator/save_token/create_token_response 等官方扩展点。
           MCP SDK 实测 1.29.0：server/auth/router.d.ts 导出 mcpAuthRouter/mcpAuthMetadataRouter/createOAuthMetadata，router.js:97/99 已内置两个 .well-known 路径，
           provider.d.ts 定义完整 OAuthServerProvider；client/auth.d.ts 提供 OAuthClientProvider 接口 + auth()/selectResourceURL()。
           ⇒ P0/P1 的「MCP SDK ≠ 完整 AS」口径需修正为「有 Express 系 AS 骨架 + provider 接口，但 provider 实现与用户体系须自建，且只能在 Node 进程内生效」。
