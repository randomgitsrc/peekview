---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b10.md
trace_id: TPV0107-P4-progress-b10-20261130
status: completed
created: '2026-11-30'
agent: implementer
batch: b10-main-wiring
prod_touched: false
---

# P4-progress-b10 — b10-main-wiring 实现进展

> `[PROD_NOT_TOUCHED]` 仅修改 `backend/peekview/main.py`、`backend/peekview/api/auth.py`、`backend/pyproject.toml`（及本进展文件）。未触碰 `oauth/`、`services/*`、`api/entries.py`、`api/files.py`、任何测试文件、`:8080`、`~/.peekview/`、pipx。

## 1. 上游阅读与实测基线

已读：`implementer.md`、`P4-dispatch-context-implementer-b10.md`、`P4-progress-b8.md`、`P2-design.md`（§4 files_to_read 的 `main.py`/`auth.py` 行、§7.4、§8 批表）、`main.py`（全文 646 行）、`api/auth.py`（271 行）、`oauth/{server,store,wellknown}.py`（`mount_oauth` / `_register_wellknown_flat` / `register_oauth_token_resolver` / `resolve_access_token`）、`security/{credential,credential_limit}.py`、`database.py::init_db`、P3 测试 `test_tpv0107_{wellknown,csrf,access_decision,oauth_as,credential}.py`。

实测基线（改动前，`pytest tests/test_tpv0107_wellknown.py tests/test_tpv0107_csrf.py`）：**5 passed / 15 failed**，失败原因与 `b8` §4 的记录一致：

| 失败簇 | 实测原因 |
|---|---|
| `test_bdd_16_17`（6 格） | master-key 配置下 401 `{"code":"UNAUTHORIZED","message":"Invalid or missing API key"}` ⇒ 中间件未放行 `.well-known`；无 master key 时 3 格亦失败，因 `mount_oauth` 从未被 `create_app` 调用（路由不存在，落到 catch-all） |
| `test_bdd_18`（2 格） | 200/401 而非 404：未注册路由 + catch-all 把 `/.well-known/does-not-exist` 当 entry slug |
| `test_bdd_19` | `app.routes` 中不存在 `/.well-known/*`（`mount_oauth` 未装配） |
| `test_bdd_43` | `/settings` → `404 Entry not found: settings`（`FRONTEND_ROUTES` 缺 `settings`） |
| `test_tpv0107_csrf.py`（4 项） | `POST /api/v1/admin/oauth/clients` → **405**（`mount_oauth` 未装配 ⇒ 路由不存在） |

关键契约核对：
- `oauth/store.py:1101-1106` 已提供 `register_oauth_token_resolver()` 且**模块导入即自调用**；`security/credential.py:224-234` 另有动态 import 兜底 ⇒ `at_` resolver 只需在装配处显式登记（幂等）。
- `oauth/server.py:428-436` `mount_oauth(app)` = `_register_wellknown_flat`（`add_api_route` 扁平注册，BDD-19 需要）+ `include_router(router)` + 构造 `app.state.oauth_store/oauth_service` + `register_grants`。
- `database.py:476-536` `init_db(db_path, run_migrations=False, oauth_enabled=False)`；`oauth_enabled=True` 才 `create_all` 全表并 `_ensure_oauth_tables`。
- `config.oauth` 存在于 `PeekConfig`（`config.py:460`，默认 `PeekOAuth()` ⇒ `enabled=False`）。
- `FRONTEND_ROUTES` 原为 `frozenset({"", "explore", "settings/apikeys", "login"})`；fitness 测试 `test_bdd_43_...` 断言其**精确等于**六元素集合。

## 2. 改动清单（3 个文件）

### 2.1 `backend/peekview/main.py`

1. **`FRONTEND_ROUTES`** → `frozenset({"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"})`（派发 B-1/B-2，BDD-43；同时满足 `test_tpv0107_fitness.py::test_bdd_43_...` 的精确集合断言与 `test_c4_c5_...` 的保留 slug 守卫）。
2. **`init_db` 两处传 `oauth_enabled=config.oauth.enabled`**：`create_app`（`:203`）+ `lifespan`（`:94`）。前者决定 `create_app` 即建 AS 四表（P3 测试全部走 `create_app` 直取 `app.state.engine`，不等 lifespan）；后者保证 uvicorn 真实启动路径一致。**两处都改是必须的**——只改 lifespan 时测试侧仍 `no such table`，只改 `create_app` 则真实启动路径与测试路径行为分裂。
3. **`mount_oauth(app)` 装配**（`_setup_static_files(app)` 之前）：条件 `config.oauth.enabled`，并先调 `register_oauth_token_resolver()`（使 `classify()` 识别 `at_` 后能解析为 `Credential`，派发第 2 项）。
4. **`api_key_auth` 中间件放行面**：
   - 新增 `.well-known/*` 与 `/oauth/*` 前缀（BDD-16/17/18，`b8` §4 第 3 项）；
   - **`pv_` 两处硬编码字面量 → `CREDENTIAL_PREFIXES`**（P2 §4 `main.py:345`/`:351` 点名「必须同批同改」，P1 §4.2 W-2 补注），且 `Authorization: Bearer` 载体同时接受 `at_`（P2 §4 要求 OAuth token 不被中间件拦截）。
5. **catch-all 对 `.well-known` 直接 404**：`path == ".well-known" or path.startswith(".well-known/")` → `HTTPException(404, "Not found")`，不再落到 `resolve_entry_raw` 产生 "Entry not found"（BDD-18）。
6. **中间件 `Authorization: Bearer` 分支的死代码修复**（详见 §3 [DESIGN_GAP]）。

### 2.2 `backend/peekview/api/auth.py`

`PATCH /me`（`:208`）、`DELETE /me`（`:234`）、`POST /change-password`（`:258`）三处 `Depends(require_auth)` → `Depends(require_non_oauth_auth)`；`GET /me` 保持 `Depends(require_auth)`（P2 §4 `auth.py:191-271` 明确要求）。实测 `test_z1_forbidden_endpoints_reject_full_scope_admin_oauth_token` **1 passed**（19 个禁授端点全部 403）。

### 2.3 `backend/pyproject.toml`

`dependencies` 追加 `"authlib>=1.3.0"`（`b7` progress 提示需同步；venv 实测 1.9.10）。

## 3. 实现决策记录

[DESIGN_GAP: 派发指引只要求「中间件放行面新增 .well-known 与 /oauth 前缀」，未提及 `main.py:380` 的 `len(token.split(".")) != 3 and token == api_key` 是**恒假死代码**（注释写「3 段 JWT 就放行」但条件要求「不是 3 段」）。该缺陷使「已设 master key 时携带合法会话 JWT 的一切请求被 401」，`test_bdd_2` 的 cfg_idx=1（master-key 分支）与 `P4-progress-b4.md:50` 均指向此处。我改为 `if len(token.split(".")) == 3 or token == api_key`，既有「非 JWT 形态的 master key」行为不变]

[DESIGN_GAP: `init_db(oauth_enabled=)` 在 `create_app` 与 `lifespan` **两处**都传。派发指引只点名前者，但 `lifespan` 是其真实启动路径的同名调用，只改一处会使测试与生产启动路径行为分裂]

[DESIGN_GAP: `.well-known` 的干净 404 落在 `serve_spa_catchall` 内而非独立路由。P2 §4 只要求「未知子路径不产生 Entry not found」，未指定实现位置；放在 catch-all 内可覆盖任意未知子路径，且无需新增路由条目影响 BDD-19 的 index 断言]

## 4. 自检实测结果

| # | 命令 | 结果 |
|---|---|---|
| 1 | `pytest tests/test_tpv0107_wellknown.py tests/test_tpv0107_csrf.py -o addopts="" --tb=no -q` | **15 passed, 0 failed**（exit 0）—— 改动前为 5 passed / 15 failed |
| 2 | `pytest tests/ -o addopts="" --tb=no -q` | **4 failed, 1274 passed, 3 skipped**（exit 0）—— 改动前为 32 failed；剩余 4 项**均不属 b10 范围**（见 §5） |
| 3 | `make lint` | `All checks passed!`，**exit 0** |
| 4 | `pytest tests/test_tpv0107_wellknown.py tests/test_content_negotiation.py -o addopts="" --tb=no -q`（P2 派发给 b10 的 `tests_filter`） | **44 passed** |

## 5. 全量剩余 failed 项清单与原因（4 项，均非 b10 范围）

| 用例 | 实测根因 | 归属 / 为何不在 b10 |
|---|---|---|
| `test_tpv0107_credential.py::test_bdd_8_anonymous_endpoints_unchanged_with_invalid_credentials` | `GET /api/v1/entries/{private_slug}` 匿名返回 **200**，断言期望 404（`test:318`）。根因在 `services/entry_service.py::can_read_entry` 的 `_fallback_credential(None, user_id=None, ...)` 归一结果——实测匿名凭据对私有 entry 被判为可读 | `services/entry_service.py`（b4）。`main.py` 与本文件无 OAuth/入口相关差异：该用例的 app 为 `oauth_enabled=False`，不经过 `mount_oauth`，也不经过我改的 `.well-known`/`/oauth` 放行分支 |
| `test_tpv0107_access_decision.py::test_bdd_30_scope_never_escalates_user_resource_permission` | 带 `read+write` scope 的 OAuth token **PATCH 他人私有 entry 返回 200**（`test:494` 期望 403/404）。根因在 `services/entry_service.py` 的 write 路径 L4 判定（`decide` 的 resource 档位） | `services/entry_service.py`（b4）。Z1（同文件、同 OAuth token 载体）在我改完 `api/auth.py` 后已 1 passed，证明 OAuth token 本身能被正确 classify 与阻断 |
| `test_tpv0107_oauth_as.py::test_bdd_23_tampered_aud_iss_scope_and_empty_scope_rejected` | `sqlite3.IntegrityError: UNIQUE constraint failed: oauth_tokens.token_hash`（`test:394` 的 `_mint`）——同一 payload 重复 mint（`t_empty_scope` 与 `t_none_scope` 的 `tok_scope` 都是 `""`）触发唯一约束 | 测试自身的 mint helper 冲突（P3 测试文件，b7 归属；本批严禁改测试）。**与 `main.py`/`auth.py` 无关**：异常发生在 `create_app` 之外的直接 `Session` 写入 |
| `test_tpv0107_oauth_as.py::test_bdd_24_26_27_oauth_disabled_default_and_single_app_adapter` | `assert oauth_routes_off == []` 命中 `['/docs/oauth2-redirect']`——FastAPI 内建的 Swagger OAuth2 重定向路由，其 path 含子串 `oauth` | **测试断言过宽**（P3 测试文件，b7 归属；本批严禁改测试）。FastAPI 0.138.0 任何 app 都带该路由（`.venv/bin/python -c "from fastapi import FastAPI; print([r.path for r in FastAPI().routes])"` 实测含 `/docs/oauth2-redirect`），与 b10 装配无关 |

## 6. 合规自查

- `git diff HEAD --stat` 确认本批仅触碰 3 个文件：`main.py`(+49/−11)、`api/auth.py`(+7/−3)、`pyproject.toml`(+1)。
- 工作区中 `api/entries.py`、`api/files.py`、`services/*`、`oauth/`、`tests/*` 的既有改动**均为 b1–b9 批次遗留**，本批零新增改动（`git stash` 隔离复跑已证实：把我的 3 个文件 stash 掉后，上述 4 项失败**同样失败**）。
- `allow_local` 边界未触碰（`api/entries.py` 不在本批改动内）。
- `[PROD_NOT_TOUCHED]`：全部实测在 `tmp_path` 隔离实例内，未触碰 `~/.peekview/`、`:8080`、pipx 服务。
- 未改任何 P3 测试以迁就实现。
- 未改 `oauth/`、`services/*`、`api/entries.py`、`api/files.py`。
