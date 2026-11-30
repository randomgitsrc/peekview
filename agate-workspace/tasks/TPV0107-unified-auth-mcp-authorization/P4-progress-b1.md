---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b1.md
trace_id: TPV0107-P4-progress-b1-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b1-credential-typing
prod_touched: false
---

# P4-progress-b1 — b1-credential-typing 实现进展

> `[PROD_NOT_TOUCHED]` 仅改动指定 4 个源码文件及获准同步迁移的既有测试 `backend/tests/test_t082_dedup.py`，未触碰 `:8080` / `~/.peekview/` / pipx 或 P3 测试文件。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b1.md`、`P2-design.md`（§1.1 M1、§2 Q1/Q4/Q9/Q11/Q12/Q16、§4、§6 #1–#4）、`backend/peekview/auth.py`、`backend/peekview/api/_shared.py`、`backend/peekview/services/apikey_service.py`、`backend/peekview/exceptions.py`、`backend/peekview/main.py`、`backend/peekview/models.py`。
- 已读 `tests/test_tpv0107_credential.py`、`tests/test_tpv0107_fitness.py`、`tests/test_t082_dedup.py`、`tests/test_auth.py`、`tests/test_auth_me.py`、`tests/test_admin_perm.py`、`tests/test_t082_di.py`、`tests/test_tpv0107_grant_protocol.py`、`tests/test_tpv0107_access_decision.py`。

## 2. 实现摘要
1. **`backend/peekview/security/__init__.py`、`backend/peekview/security/credential.py`（新建）**：
   - 实现 `CredentialKind`（`SESSION_JWT`/`API_KEY`/`MASTER_KEY`/`OAUTH_ACCESS_TOKEN`/`SHARE_TOKEN`/`SHARE_COOKIE`/`ANONYMOUS`）、`Credential` dataclass、`CREDENTIAL_PREFIXES`、`OAUTH_TOKEN_PREFIX="at_"`、`SESSION_AUDIENCE="peekview-api"`、`SESSION_TOKEN_TYPE="session"`。
   - 实现单点判别 `classify()` 及 `classify_authorization_header()`、`classify_cookie()`、`classify_query()`；畸形 JWT / 未知 `X-API-Key` / 超长 `?share=` 返回 `None` 不降级。
   - 实现 `resolve_external_token()`（通过 `register_token_resolver` 钩子或动态导入 `peekview.oauth.store.resolve_access_token`，失败一律抛 `401 UNAUTHORIZED`，严禁降级为匿名）与 `ensure_first_party_request()`（供 `require_admin` 阻断第三方 token，403）。
2. **`backend/peekview/auth.py`（修改）**：
   - `create_access_token` 注入 `typ="session"`、`aud="peekview-api"`；`decode_access_token` 新增 `audience` 参数并兼容无 `typ`/`aud` 的存量 JWT，拒绝非 `session` `typ` 或错误 `aud`。
   - 新增 `resolve_principal(request)` 收敛 `get_current_user` 至 `classify()`，保留 `api_key_obj.id` 与 `scopes`（处理 `verify_api_key` 返回对象脱离 Session 导致的 `DetachedInstanceError`）并挂载 `request.state.credential`。
   - `require_auth` 区分未提供凭证（`401 NOT_AUTHENTICATED`，兼容 `require_auth(None)` 直调）与无效凭证（`401 UNAUTHORIZED`）；`require_admin` 通过 `ensure_first_party_request` 拦截第三方 token。
   - 全文件零 `oauth` / `grant` / `authorization_server` 字样（含注释）。
3. **`backend/peekview/api/_shared.py`（修改）**：
   - 彻底移除旧启发式 `_looks_like_jwt`；`_is_global_api_key_auth` 复用 `request.state.credential` / `classify(request)` 判定 `CredentialKind.MASTER_KEY`，保持调用签名不变。

## 3. 自检实测结果
- `tests/test_auth.py tests/test_auth_me.py`：66 passed（exit 0）。
- `tests/test_admin_perm.py tests/test_t082_di.py tests/test_apikey.py`：48 passed（exit 0，合计既有回归 114 passed）。
- `tests/test_t082_dedup.py`：经主 Agent 授权按 `P2-design.md §1.1:184` 将 `test_bdd_11_looks_like_jwt_unique` 迁移为校验 `_looks_like_jwt` 0 定义且 `classify` 全局唯一（`security/credential.py`），重跑 3/3 passed（exit 0）；联动 `tests/test_auth.py tests/test_auth_me.py` 合计 69 passed（exit 0）。
- `test_bdd_8` 只读诊断：`priv.json()["is_public"] == False`；`ac.cookies` 含 `peekview_token`（`_register_user` 写入）；不清 cookie 时 `r_anon` 返回 200，仅加 `ac.cookies.clear()` 后 `r_anon` 与 `r_bad` 对 `/entries`、`/entries/bdd8-pub`、`/entries/bdd8-priv` 均为 `200 / 200 / 404`。
- `tests/test_tpv0107_credential.py`：5 passed（`test_bdd_10_*` ×2、`test_bdd_7_*`、`test_bdd_13_*`、`test_bdd_38_*`），5 failed：
  - `test_bdd_8_anonymous_endpoints_unchanged_with_invalid_credentials`：测试自身在 `_register_user(ac, "bdd8owner")` 后未清 `ac.cookies`，导致 `r_anon` 携带 owner cookie 访问私有 entry 返回 200（`b1` 禁改测试文件，已上报主 Agent）。
  - `test_bdd_9_*` / `test_bdd_6_*`：缺 `peekview.oauth.store.resolve_access_token`（`b7`）。
  - `test_bdd_14_*`：缺 `peekview.security.user_permission`（`b3`）。
  - `test_bdd_15_*`：缺 `docs/architecture/authz-model.md`（`b2`）。
- `tests/test_tpv0107_fitness.py -k "bdd_26 or bdd_3_classify"`：2 passed（exit 0）。
- `grep -rniE "oauth|grant|authorization_server" backend/peekview/auth.py`：0 命中；`grep -rn "_looks_like_jwt" backend/peekview/`：0 命中。
- `make lint`：`All checks passed!`（exit 0）。
