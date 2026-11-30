---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b7.md
trace_id: TPV0107-P4-progress-b7-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b7-oauth-core
prod_touched: false
---

# P4-progress-b7 — b7-oauth-core 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定创建 `backend/peekview/oauth/__init__.py`、`backend/peekview/oauth/store.py`、`backend/peekview/oauth/grants.py`、`backend/peekview/oauth/starlette_adapter.py`（及本进展文件）。未修改 `auth.py`、`models.py`、`main.py`、`pyproject.toml` 或任何测试文件。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b7.md`、`P2-design.md`（§1.4 候选 A、§2 Q1/Q2/Q3/Q6/Q7/Q9、§4、§8）。
- 已读 `backend/tests/test_tpv0107_oauth_as.py`、`test_tpv0107_credential.py`（`test_bdd_9`、`test_bdd_6`）、`test_tpv0107_oauth_lifecycle.py`（`test_bdd_20`、`test_bdd_22`）、`test_tpv0107_csrf.py`、`test_tpv0107_wellknown.py`。
- 已读 `backend/peekview/{models,config,auth,main,database}.py`、`security/{credential,grant_model,credential_limit,access_decision}.py` 及 `backend/pyproject.toml`。
- 已检查 `backend/.venv` 中的 `authlib==1.9.10`（`oauth2/rfc6749`、`rfc7009`、`rfc7636` 与 `integrations/flask_oauth2` 参照模式）。

## 2. 实现摘要
1. **`backend/peekview/oauth/store.py`（新建）**：
   - 实现 `OAuthStore`（持久化 `OAuthClient`、`OAuthGrant`、`OAuthToken`、`OAuthConsentPending` 四表，无 SQL 外键，支持 client 启停/撤销、consent pending CSRF 单次消费、grant 复用与撤销、token 生成/落库/单条吊销/整链吊销）。
   - 实现 `OAuthGrantAdapter` 对接 `security.grant_model.GrantProtocol` 与 `GrantLifecycle`。
   - 实现 `resolve_access_token(request_or_engine, raw_token, *, expected_aud="peekview-api", expected_iss=None, config=None)` 并调用 `register_oauth_token_resolver()` 注册到 `security.credential.register_token_resolver(CredentialKind.OAUTH_ACCESS_TOKEN, ...)`：
     - 签名校验优先取 `config.oauth.signing_secret`，为空回退 `_load_or_generate_secret_key(config.auth.secret_key)`；
     - 严格校验 `exp`（JWT + DB）、`typ`（若存在须为 `"oauth_access"`）、`aud`（精确匹配）、`iss`（取 `config.oauth.issuer_url` / `config.server.base_url` / `request.base_url`）；
     - 有状态查库校验 `OAuthToken`（未撤销且未过期）、`OAuthGrant`（`GrantLifecycle.check == ACTIVE`）、`OAuthClient`（`is_active` 且未撤销）、`User`（`is_active`）；
     - 有效 scope 取 `grant.scopes ∩ jwt.scope`（若 `token.scope` 非空亦交集）；`grant.scopes` 为 `None` 保持 `None`，为空串或交集为空返回 `frozenset()`，由 L2 缺省拒绝。
2. **`backend/peekview/oauth/grants.py`（新建）**：
   - 实现 `StrictS256CodeChallenge`：强制授权与换码均使用 PKCE `S256`（拒绝缺失、`plain`、错 verifier）。
   - 实现 `PeekAuthorizationCodeGrant`：支持 public (`none`) 与 confidential (`client_secret_basic`/`client_secret_post`) 客户端认证，authorization code 原子单次消费（`code_used_at IS NULL`），重放返回 400。
   - 实现 `PeekRefreshTokenGrant`：启用 `INCLUDE_NEW_REFRESH_TOKEN = True` 实施 Refresh Token Rotation；重放已消费的旧 refresh token 时立即调用 `revoke_grant_chain` 吊销整条 `OAuthGrant` 链下全部 token。
   - 实现 `PeekRevocationEndpoint`（RFC 7009）及 `register_grants(server, *, store=None, require_pkce=True)`。
3. **`backend/peekview/oauth/starlette_adapter.py`（新建）**：
   - 实现 `StarletteOAuth2Payload`、`StarletteOAuth2Request`（兼容 `http://test` 及反代场景，零外网请求）、`StarletteJsonPayload`、`StarletteJsonRequest` 及 `StarletteAuthorizationServer`（封装 `authlib.oauth2.rfc6749.AuthorizationServer`，提供同步/异步请求响应适配与 `at_` JWT + `rt_` refresh token 默认生成器）。
4. **`backend/peekview/oauth/__init__.py`（新建）**：
   - 导出核心类与函数。

## 3. 自检实测结果
- Import 检查（`StarletteAuthorizationServer`, `register_grants`, `resolve_access_token`）：**`IMPORTS_OK`**（exit 0）。
- `make lint`（`ruff check peekview/ tests/`）：**`All checks passed!`**（exit 0）。
- `pytest tests/test_tpv0107_oauth_as.py -k "test_bdd_28 or test_bdd_24"`：exit 1（预期阶段性未 wiring：`test_bdd_28` 在 `POST /api/v1/admin/oauth/clients` 报 405，属 `b8`/`b10` 范围；`test_bdd_24` 命中 FastAPI 内置 `/docs/oauth2-redirect`）。
- 隔离端到端核心逻辑验证脚本（`/tmp` 临时库 + `init_db(..., oauth_enabled=True)` + `socket.create_connection` 禁网）：PKCE S256 强制、code 单次消费、refresh rotation、旧 refresh token 重放吊销整条 grant 链、`resolve_access_token`（坏签名/过期/错 aud/错 iss/scope 交集/None 与空 scope/用户禁用/client 吊销/RFC 7009 吊销）全部通过（**`ALL_B7_UNIT_CHECKS_PASSED`**）。

## 4. 下游同步提示（供主 Agent / b9 / b10）
- **依赖声明同步**：核查 `backend/pyproject.toml` `dependencies` 当前尚未包含 `authlib>=1.3.0`（本批按约束未改动 `pyproject.toml`），建议由主 Agent / `b9` 或 `b10` 补入，避免脱离本地 `.venv` 后缺依赖。
