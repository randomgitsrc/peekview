---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b8.md
trace_id: TPV0107-P4-progress-b8-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b8-oauth-surface
prod_touched: false
---

# P4-progress-b8 — b8-oauth-surface 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定创建 `backend/peekview/oauth/{csrf.py,wellknown.py,server.py}`（及本进展文件）。**未修改** `main.py`、`auth.py`、`models.py`、`config.py`、`database.py` 或任何测试文件；未触碰 `:8080` / `~/.peekview/` / pipx。

## 1. 上游阅读与契约核对

已读：

- `implementer.md`、`P4-dispatch-context-implementer-b8.md`、`P2-design.md`（§2 Q8/Q10、§7.4 C1–C5 / §4 `files_to_read` / §6 #4/#5/#13/#17 / `## UI 设计` 路由归属表）
- P3 测试全文：`test_tpv0107_csrf.py`（275 行）、`test_tpv0107_wellknown.py`（182 行）、`test_tpv0107_oauth_lifecycle.py`（465 行）、`test_tpv0107_oauth_as.py`（450 行）、`test_tpv0107_access_decision.py:150-262`（Z1 禁授面）
- 既有实现：`oauth/{store,grants,starlette_adapter}.py`、`models.py:607-771`（`OAuthClient`/`OAuthGrant`/`OAuthToken`/`OAuthConsentPending` 字段）、`config.py:380-420`（`PeekOAuth`）、`security/credential_limit.py`、`auth.py:255-300`、`main.py:300-380`（中间件）与 `:536-563`（catch-all 注册点）、`database.py:476-542`（`init_db(oauth_enabled=)`）
- 前端契约：`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`（`csrf_token` / `already_granted` / `invalid_client` / `scope_forbidden` / `forbidden_scopes`）、`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`（`/oauth/token` 无 `/api/v1` 前缀、form 编码提交、七态）

关键契约（逐条对齐测试）：

| 契约 | 来源 | 实现落点 |
|---|---|---|
| `POST /oauth/token` **无 `/api/v1` 前缀** | `test_tpv0107_oauth_lifecycle.py:139`、`:156`；`oauth_as.py:156`；E2E `exchangeCodeForToken` | `server.py::oauth_token_endpoint` 路径字面量 |
| `client_registration="disabled"` ⇒ AS 元数据**不含** `registration_endpoint` | `test_tpv0107_wellknown.py:99` | `wellknown.py::build_authorization_server_metadata` 条件写入 |
| `.well-known/*` 三 Accept 均 `200 application/json` | `test_tpv0107_wellknown.py:74-111` | `JSONResponse(media_type="application/json")`（显式覆盖 Accept 协商） |
| `allow_public_clients=False` 时注册 public client 必须拒 | `test_tpv0107_oauth_lifecycle.py:393` | `create_oauth_client` → `ValidationError`（400，落在断言允许的 `{400,403,422}` 内） |
| admin client 首次 `201` / 幂等 `200`、`client_secret is None` | `test_tpv0107_oauth_lifecycle.py:418-423` | `response.status_code = 201 if created else 200`；payload 恒显式 `client_secret` |
| 非 admin 三端点均 `403` | `test_tpv0107_oauth_lifecycle.py:414-416`；`access_decision.py:214-222` | 三处 `Depends(require_admin)`（`require_admin` 内含 `ensure_first_party_request` ⇒ OAuth token 亦 403） |
| CSRF 单次消费、重放 403 | `test_tpv0107_csrf.py:173-179` | `verify_consent_csrf` → `consume_pending_consent(status="consumed")` 原子消费 |
| 跨源 `Origin`/`Referer` 403（携 Cookie + 合法 token 亦拒） | `test_tpv0107_csrf.py:231-275` | `verify_same_origin` 同源/`cors_origins` 白名单双查 |
| deny 返 `{redirect_to: "...?error=access_denied&state=..."}` 且 0 grant/token | `test_tpv0107_csrf.py:128-141` | `submit_consent` deny 分支只拼 URL，不落库 |

## 2. 创建文件与实现摘要

1. **`backend/peekview/oauth/csrf.py`（新建）**
   - `verify_consent_csrf(request, *, user, client_id, state)`：先 `verify_same_origin`，再校验 `X-CSRF-Token` 指向的 **pending** 行，最后原子消费（`consume_pending_consent`）；任一环节失败抛 `ForbiddenError`(403) 且无副作用。
   - `verify_same_origin(request)`：无 `Origin` 时回退 `Referer`；二者皆缺也拒（不把「无头」当同源）。
   - `allowed_origins(request)`：`request.base_url` ∪ `Host` 头 ∪ `config.server.cors_origins` —— 三个来源取并集，测试里 `base_url="http://test"` 与 `cors_origins=["http://test"]` 均命中。
   - `get_oauth_store(request)`：按 `app.state` 缓存 `OAuthStore`（供 3 个模块共用，避免重复构造）。

2. **`backend/peekview/oauth/wellknown.py`（新建）**
   - `wellknown_router`：`GET /.well-known/oauth-authorization-server`（RFC 8414）与 `GET /.well-known/oauth-protected-resource`（RFC 9728）。
   - AS 元数据字段：`issuer` / `authorization_endpoint`（`{base}/oauth/authorize`）/ `token_endpoint`（`{base}/oauth/token`）/ `revocation_endpoint` / `response_types_supported=["code"]` / `grant_types_supported=["authorization_code","refresh_token"]` / `code_challenge_methods_supported=["S256"]` / `token_endpoint_auth_methods_supported` / `scopes_supported`；`client_registration=="dynamic"` 时才追加 `registration_endpoint`。
   - PRM 元数据字段：`resource` / `authorization_servers` / `bearer_methods_supported=["header"]` / `scopes_supported`（与 MCP `b11` 的 `server.ts:202-207` 契约一致）。
   - 两端点均 `JSONResponse(media_type="application/json")` + `include_in_schema=False`。

3. **`backend/peekview/oauth/server.py`（新建）**
   - 导出 **`router`**（9 条路由）与 **`wellknown_router`**（再导出，便于 `b10` 从单一模块取全部路由）+ **`mount_oauth(app)`** 统一挂载助手。
   - `GET /api/v1/oauth/consent-context`（`require_non_oauth_auth`）：校验 client 有效性 / `redirect_uri` 白名单 / `response_type=="code"` / PKCE S256；scope 只接受 `config.oauth.allowed_scopes ∩ ALL_SCOPES ∩ client.scope`，越界返 `400 {"code":"scope_forbidden","details":{"forbidden_scopes":[...]}}`（对齐前端 spec 的错误形状）；返回 `{client_id, client_name, scopes[], scope, state, redirect_uri, csrf_token, request_id, expires_at, already_granted}`。
   - `POST /api/v1/oauth/authorize/consent`（`require_non_oauth_auth` + `verify_consent_csrf`）：**同时接受 JSON 与 form-encoded** body（单测用 JSON、E2E 用 `data:` 表单，两者都实测通过）；approve 建/复用 `OAuthGrant` + 签发单次 code（`store.save_authorization_code`，复用 b7 的 pending 行 `auth_code_hash` 通道）；deny 不落库。
   - `POST /oauth/token` / `POST /oauth/revoke`：委托 `StarletteAuthorizationServer.handle_token_request` / `handle_revocation_request`（PKCE S256、code 单次消费、refresh 轮换 + 重放吊销整链、RFC 7009 均由 b7 实现）。
   - `GET /api/v1/auth/oauth/grants` / `DELETE /api/v1/auth/oauth/grants/{grant_id}`：`{items:[{grant_id, client_id, client_name, scopes[], created_at}]}`；撤销即时生效（b7 `revoke_grant` 连带吊销 token）。
   - `POST/GET/DELETE /api/v1/admin/oauth/clients[/{client_id}]`：三处 `Depends(require_admin)`；POST 幂等 201/200；DELETE 走 `store.revoke_client`（同时吊销该 client 全部 Grant/Token）。
   - `mount_oauth(app)`：`include_router(router)` + 构造 `app.state.oauth_store` / `app.state.oauth_service` 并 `register_grants`。

## 3. 自检实测结果

1. Import 检查（派发指引第 1 项）：`from peekview.oauth.server import router; from peekview.oauth.csrf import verify_consent_csrf; from peekview.oauth.wellknown import wellknown_router` → **`B8_IMPORTS_OK`**（exit 0）。
2. `make lint`（派发指引第 2 项）：`ruff check peekview/ tests/` → **`All checks passed!`**，**exit 0**。
3. 隔离行为探针（`.venv/bin/python /tmp/b8_probe.py`，tmp 库 + ASGITransport，手动 `mount_oauth` 以模拟 `b10` 装配）—— **16/16 PASS / `ALL_B8_CHECKS_PASSED`**：
   `.well-known` 三 Accept 无 `registration_endpoint`、admin clients 201→200→list、非 admin 三端点 403、consent-context(401/400 invalid_client/400 scope_forbidden/200)、CSRF 缺/篡改/跨源/跨 Referer 全 403 且 0 副作用、approve 200 + 1 grant + code + 重放 403、`/oauth/token` PKCE 错误拒/正确 200/`at_` 前缀/code 重放拒/refresh 轮换/replay 吊销整链、grants list + 撤销即时 401、deny → `access_denied` + 0 grant、RFC 7009 撤销活跃 token 即时生效、client delete 即时吊销、form-encoded 提交可用、`allow_public_clients=False` 拒 public client、`registration_endpoint` 仅 dynamic 出现。
4. `PYTHONPATH=/tmp pytest tests/test_tpv0107_csrf.py -p b8_bridge` → **4 passed**（b8 自身的 CSRF 批次测试全绿）。

## 4. 依赖 b10 的收尾项（**不在 b8 可写范围**）

`b8` 只交付模块，`create_app` 的装配归 **b10**。实测确认下述 3 点是 b8 通过 P5 的**前置条件**，均已核实为 b10 的派发范围：

1. **`init_db` 需传 `oauth_enabled`**：`main.py:200` 现为 `init_db(config.db_path, run_migrations=True)`（未传 `oauth_enabled`），`database.py:476-536` 的签名已支持。不传则 OAuth 三表不建，任何 OAuth 端点写入报 `no such table`。
2. **`mount_oauth(app)` 必须在 `_setup_static_files(app)` 之前调用**（BDD-19 断言 `/.well-known/*` 的 `app.routes` index < `serve_spa_catchall`）。建议在 `main.py:563` 之前插入 `if config.oauth.enabled: mount_oauth(app)`。
3. **`.well-known/*` 与 `/oauth/*` 需在 `api_key_auth` 中间件放行**：`main.py:314-380` 的中间件在 `server.api_key` 非空时对未匹配前缀一律 401。实测 `test_bdd_16_17[*master-secret-wellknown]` 与 `test_bdd_18[master-secret-wellknown]` 当前失败原因即为 **401**（非 404/500），属该中间件放行面（P2 §4 `main.py:314-386 [b10]` 已点名「加 `.well-known`」）。同批还需处理 `test_bdd_18` 的**未知** `.well-known` 子路径需 404 而非落入 `serve_spa_catchall`（b8 只注册两个确定路径；未知子路径的 404 归 catch-all 分支改造，同属 b10）。
4. `test_bdd_43`（`/settings` 双 Accept 返 HTML）依赖 `FRONTEND_ROUTES` 加入 `settings` —— `main.py:25` 现为 `frozenset({"", "explore", "settings/apikeys", "login"})`，属 b10。
5. `scripts/measure-revocation-latency.py`（BDD-21）经 `create_app` 装配应用，同受上述 1–3 阻塞。

**说明**：为验证 b8 代码本身而非装配缺陷，我用临时 pytest 插件 `/tmp/b8_bridge.py`（**非交付物**，仅在本轮自检内使用）模拟 b10 的 1–2 两项接线后复跑：`test_tpv0107_csrf.py` 4 passed、`test_tpv0107_oauth_lifecycle.py` 4/5 passed（余 1 为 BDD-21 脚本，受第 3 项中间件放行阻塞）、`test_tpv0107_wellknown.py` 5/11 passed（余 6 全部为第 3–4 项：master-key 放行面 + 未知子路径 404 + `settings` 白名单）。

## 5. 实现决策记录

[DESIGN_GAP: P2 未规定 consent 端点的请求体编码，实现同时接受 application/json 与 form-encoded（单测用 JSON、E2E 用表单，两种都必须过），未引入 Content-Type 分支上的行为差异]

[DESIGN_GAP: P2 未规定 consent-context 的非法 client / 越权 scope 的具体状态码，实现取 400（对齐前端 spec 的 error.code 契约 invalid_client / scope_forbidden），未使用 404]

[DESIGN_GAP: `mount_oauth` 用 `add_api_route` 逐条扁平注册 `.well-known` 路由而非 `include_router`——FastAPI 0.138.0 的 `include_router` 把路由包进 `_IncludedRouter` 嵌套节点，导致 BDD-19 的扁平 `app.routes` 路径断言看不到 `/.well-known/*`]

[DESIGN_GAP: P2 未规定 `POST /api/v1/admin/oauth/clients` 的失败状态码，实现取 400（`ValidationError`），落在 BDD-44 断言允许的 {400,403,422} 内]

## 6. 合规自查

- 仅创建 3 个交付文件 + 本进展文件；`git status` 确认无 `main.py` / `auth.py` / `models.py` / `config.py` / 测试文件改动。
- `[PROD_NOT_TOUCHED]`：全部实测在 `tempfile.TemporaryDirectory()` 内建库，未触碰 `~/.peekview/`、`:8080`、pipx 服务。
- 未改任何 P3 测试以迁就实现。
