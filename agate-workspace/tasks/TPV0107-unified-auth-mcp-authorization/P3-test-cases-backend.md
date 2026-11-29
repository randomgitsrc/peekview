---
phase: P3
task_id: TPV0107
type: test-cases
parent: P3-dispatch-context-test-designer-backend.md
trace_id: TPV0107-P3-test-cases-backend-20261129
status: ready
created: '2026-11-29'
agent: test-designer
domain: backend
test_code_dir: backend/tests
prod_touched: false
---

# P3-test-cases-backend — TPV0107 后端域 TDD 红灯测试用例清单

> `[PROD_NOT_TOUCHED]` 全部测试通过 `conftest.py`（`isolate_config_file`）与 `tmp_path` 隔离运行，不触碰 `:8080` / `~/.peekview/` / pipx。
> 所有未实现模块（`peekview.security.*`、`peekview.oauth.*`）均通过 `_find_spec_safe` + `importlib.util.find_spec` 分段探测并抛出纯 `AssertionError`，确保 0 `ModuleNotFoundError` / 0 `Traceback` / 0 collection error。

## 1. 产出的 8 个后端测试文件

| # | 测试文件路径 | 对应批次 | 收集用例数（含参数化展开） |
|---|---|---|---|
| 1 | `backend/tests/test_tpv0107_credential.py` | `b1` | 10 |
| 2 | `backend/tests/test_tpv0107_grant_protocol.py` | `b2` | 6 |
| 3 | `backend/tests/test_tpv0107_access_decision.py` | `b3–b6`, `b9`, `b10` | 9 |
| 4 | `backend/tests/test_tpv0107_fitness.py` | `b3` | 6 |
| 5 | `backend/tests/test_tpv0107_oauth_as.py` | `b7`, `b9` | 4 |
| 6 | `backend/tests/test_tpv0107_oauth_lifecycle.py` | `b8` | 5 |
| 7 | `backend/tests/test_tpv0107_csrf.py` | `b8` | 4 |
| 8 | `backend/tests/test_tpv0107_wellknown.py` | `b8`, `b10` | 11 |
| **合计** | **8 个新建文件** | — | **55** |

## 2. 测试函数 ↔ BDD / 交接要点映射表

| 测试文件 | 测试函数 | 覆盖 BDD / 交接要点 | 核心断言 |
|---|---|---|---|
| `test_tpv0107_credential.py` | `test_bdd_10_classify_module_and_four_credential_kinds` | BDD-10 | `classify()` 区分 `pv_`、`at_`、3 段 JWT、`MASTER_KEY`、`?share=`、`peekview_share_<slug>` 与垃圾串 |
| `test_tpv0107_credential.py` | `test_bdd_10_classify_failure_never_downgrades_cookie_and_headers` | BDD-10 | Cookie/Authorization/X-API-Key/超长 `?share=` 判别失败返回 `None` 且 `/auth/me` 返回 401 无 5xx |
| `test_tpv0107_credential.py` | `test_bdd_7_auth_required_endpoint_distinguishes_invalid_credentials` | BDD-7 | 错签名/过期/畸形凭证访问 `/auth/me` 全部返回 `401 UNAUTHORIZED` |
| `test_tpv0107_credential.py` | `test_bdd_8_anonymous_endpoints_unchanged_with_invalid_credentials` | BDD-8 | 公开列表/公开 entry 匿名与无效凭证均 200，私有 entry 保持 404 防枚举 |
| `test_tpv0107_credential.py` | `test_bdd_9_invalid_oauth_token_never_downgrades_to_anonymous` | BDD-9 | 错签名/过期/错 `aud`/错 `iss` 的 `at_` token 访问 `/auth/me` 与公开 entry 均 401，不降级为匿名 |
| `test_tpv0107_credential.py` | `test_bdd_6_cross_resource_audience_token_rejected_without_oracle` | BDD-6 | `aud="mcp-server"` token 访问存在/不存在私有 entry 均返同构 401 |
| `test_tpv0107_credential.py` | `test_bdd_13_website_login_session_lifecycle_and_claims` | BDD-13 | 登录签发 `typ="session"`、`aud="peekview-api"`，登出后 Cookie 失效 |
| `test_tpv0107_credential.py` | `test_bdd_14_disabled_user_session_and_apikey_rejected` | BDD-14 | 用户禁用后旧 JWT、旧 `pv_` 及重新登录均 401 |
| `test_tpv0107_credential.py` | `test_bdd_15_logout_and_password_change_gap_documented` | BDD-15 | 验证无状态 JWT 登出缺口并在 `docs/architecture/authz-model.md` 显式记录 |
| `test_tpv0107_credential.py` | `test_bdd_38_legacy_jwt_and_pv_carriers_under_both_master_key_configs` | BDD-38, R1 | 无 `typ`/`aud` 存量 JWT 兼容通过；`Bearer pv_` 与 `X-API-Key: pv_` 在设/未设 master key 下全成功 |
| `test_tpv0107_grant_protocol.py` | `test_bdd_31_normalize_scopes_9_state_matrix` | BDD-31, Q4 B1 | `scopes` 9 态归一表：存量 `API_KEY(NULL)` 全权、`API_KEY("")` 全拒、`OAUTH(None/∅)` 全拒、`forbidden` 哨兵拒 OAuth |
| `test_tpv0107_grant_protocol.py` | `test_bdd_5_entry_share_adapter_grant_protocol_and_lifecycle` | BDD-5, Q3 | `EntryShareAdapter` 暴露 `scopes={"read"}` 与 `GrantLifecycle` 四态判定 |
| `test_tpv0107_grant_protocol.py` | `test_bdd_11_apikey_full_lifecycle_and_optional_scopes_column` | BDD-11 | `ApiKey.scopes` 可空列（默认 `None`）及创建→鉴权→列表（无明文）→撤销→401 闭环 |
| `test_tpv0107_grant_protocol.py` | `test_bdd_12_apikey_admin_full_privilege_boundary_and_doc` | BDD-12 | admin `pv_` 全权风险边界（已记录且被接受），非本人 `pv_` 删他人私有 404 |
| `test_tpv0107_grant_protocol.py` | `test_bdd_4_authz_model_doc_six_entities_four_questions` | BDD-4 | `docs/architecture/authz-model.md` 覆盖 L1–L4 与六元四问（L2/L3 不合并） |
| `test_tpv0107_grant_protocol.py` | `test_bdd_29_authz_model_doc_58_api_by_6_mcp_risk_table` | BDD-29, §7.2 | `docs/architecture/authz-model.md` 含 58 API × 6 MCP 工具对照表与 4 类粗粒度 scope |
| `test_tpv0107_access_decision.py` | `test_z1_forbidden_endpoints_reject_full_scope_admin_oauth_token` | Z1, BDD-30 | admin 全 4 scope OAuth token 调 16+3 禁授端点全 403；`GET /auth/me` 200；JWT/`pv_` 删 key 正常 |
| `test_tpv0107_access_decision.py` | `test_z2_z4_container_three_layer_status_and_four_branches` | Z2, Z4, BDD-30 | `POST /entries` 三层失败状态码（L3→401 / L2→403 / L4→422）与 `Container` 四分支 |
| `test_tpv0107_access_decision.py` | `test_z3_n10_r11_five_resource_kinds_and_share_admin_team` | Z3, N10, R11 | 5 类 `resource.kind` 映射、`decide(..., None)`、N10 非 owner 成员 200、admin team 5 操作 404、R11 admin+`?share=` 404 |
| `test_tpv0107_access_decision.py` | `test_bdd_30_scope_never_escalates_user_resource_permission` | BDD-30 (I1) | 含 `write` scope 的 OAuth token 改他人私有被拒、改自己私有成功 |
| `test_tpv0107_access_decision.py` | `test_bdd_32_admin_and_read_scope_never_short_circuit_team_l4` | BDD-32 (I3), R4 | admin + 全 scope OAuth/JWT 访问非成员 team entry 五动作全 404；读他人个人私有 200 |
| `test_tpv0107_access_decision.py` | `test_bdd_3_user_permission_team_owner_and_archived_five_subjects` | BDD-3, X1, X2 | `user_permission` L3 场景、`team_owner` 无 membership 行读/下 200 写/分享 404、`archived` 五主体 |
| `test_tpv0107_access_decision.py` | `test_bdd_2_48_cell_matrix_and_allow_local_delete_preserved` | BDD-2, Q15 | 48 格状态码矩阵逐格匹配 P1 表四（含 `[BASELINE_CHANGE]` team write/delete=404）及双 master key delete 列 |
| `test_tpv0107_access_decision.py` | `test_bdd_39_read_write_delete_download_allow_and_deny_pairs` | BDD-39 | 读/写/删/下载 4 类路径各具允许与拒绝双向用例 |
| `test_tpv0107_access_decision.py` | `test_c4_c5_create_entry_reserved_slug_guard_derived_from_frontend_routes` | §7.4 C4/C5 | `create_entry` 自定义 slug 保留字派生守卫（含 monkeypatch `FRONTEND_ROUTES`）与随机 slug 放行 |
| `test_tpv0107_fitness.py` | `test_bdd_26_auth_py_isolated_from_oauth_and_uses_classify` | BDD-26 | `auth.py` 调 `classify` 且零 `oauth\|grant\|authorization_server` |
| `test_tpv0107_fitness.py` | `test_bdd_3_l4_decide_unique_and_scattered_checks_removed` | BDD-3 | `def decide` 全局唯一（`security/access_decision.py`），散写 L4 模式零命中 |
| `test_tpv0107_fitness.py` | `test_bdd_3_classify_unique_and_looks_like_jwt_removed` | BDD-3 | `def classify` 全局唯一（`security/credential.py`），`_looks_like_jwt` 零命中 |
| `test_tpv0107_fitness.py` | `test_bdd_32_resource_policy_zero_is_admin_and_user_permission_unique` | BDD-32, §6 #11/#12 | `resource_policy.py` 零 `is_admin`，`def user_permission` 全局唯一 |
| `test_tpv0107_fitness.py` | `test_bdd_3_security_invariants_and_zero_expired_status` | BDD-3, X1, X2 | `<AUTHZ-SPEC>` 不变量 I-A/I-B/I-C 成立，`security/` 零 `'expired'` 状态字面量 |
| `test_tpv0107_fitness.py` | `test_bdd_43_frontend_routes_contains_settings_and_oauth_authorize` | BDD-43 | `FRONTEND_ROUTES` 精确含 `settings` 与 `oauth/authorize` |
| `test_tpv0107_oauth_as.py` | `test_bdd_28_as_tables_no_foreign_keys_and_user_delete_preserves_rows` | BDD-28 | AS 三表 `PRAGMA foreign_key_list`=[]，删除 `users` 行后 AS 行留存且后续请求返 401 |
| `test_tpv0107_oauth_as.py` | `test_bdd_25_pkce_s256_refresh_rotation_and_offline_isolation` | BDD-25 | 无外部网络（`socket.create_connection` 禁用）下 PKCE S256、code 单次消费、refresh 轮换与重放吊销整链 |
| `test_tpv0107_oauth_as.py` | `test_bdd_23_tampered_aud_iss_scope_and_empty_scope_rejected` | BDD-23 | 篡改 `aud`/`iss`、超 grant `scope`、空/缺失 `scope` 全被拒绝 |
| `test_tpv0107_oauth_as.py` | `test_bdd_24_26_27_oauth_disabled_default_and_single_app_adapter` | BDD-24, BDD-26, BDD-27 | `PeekOAuth` 默认关闭（0 路由 0 AS 表）；开启时挂载在同 FastAPI app |
| `test_tpv0107_oauth_lifecycle.py` | `test_bdd_20_four_revocation_types_take_effect_immediately` | BDD-20 | API Key / OAuth Grant / Client / 用户禁用四类撤销立即生效 |
| `test_tpv0107_oauth_lifecycle.py` | `test_bdd_22_revocation_differential_table_no_stale_allow` | BDD-22 | Grant 撤销前后差分表 0 个 `拒绝→放行` 残留格，自有凭证 `放行→拒绝` |
| `test_tpv0107_oauth_lifecycle.py` | `test_bdd_21_revocation_latency_script_outputs_method_value_environment` | BDD-21 | `scripts/measure-revocation-latency.py --json` 输出 4 类撤销的 method/latency_ms/environment |
| `test_tpv0107_oauth_lifecycle.py` | `test_bdd_44_admin_oauth_clients_idempotency_and_public_client_config` | BDD-44, §7.4, #8 | admin OAuth client 3 端点非 admin 403、幂等 201/200 及 `allow_public_clients` 配置校验 |
| `test_tpv0107_oauth_lifecycle.py` | `test_bdd_24_oauth_disabled_openapi_keeps_58_operations_and_existing_flows` | BDD-24, §7.4 C2 | OAuth 关闭时 `app.openapi()` 保持 58 项操作且既有全流程正常 |
| `test_tpv0107_csrf.py` | `test_bdd_42_consent_context_and_deny_creates_no_grant` | BDD-42 | `GET consent-context` 返 `csrf_token`；`POST deny` 返 `access_denied` 且 0 grant/0 token |
| `test_tpv0107_csrf.py` | `test_bdd_42_consent_approve_creates_grant_and_consumes_csrf_once` | BDD-42 | `POST approve` 建 1 条 Grant 并发码；同 `csrf_token` 重放返 403 |
| `test_tpv0107_csrf.py` | `test_bdd_45_rejects_missing_or_tampered_csrf_token_with_reverse_control` | BDD-45 | 携带受害者 Cookie 但缺/错 `X-CSRF-Token` 均 403 且 0 Grant；补全合法 Token 返 200 |
| `test_tpv0107_csrf.py` | `test_bdd_45_rejects_cross_origin_and_cross_referer_even_with_cookie_and_token` | BDD-45 | 跨站 `Origin`/`Referer` 即使携带 Cookie 与 `X-CSRF-Token` 仍 403 且 0 Grant；同源返 200 |
| `test_tpv0107_wellknown.py` | `test_bdd_16_17_wellknown_oauth_metadata_both_master_key_configs` | BDD-16, BDD-17 | `.well-known/*` 在设/未设 master key × 3 种 `Accept`（6 格）均 200 JSON |
| `test_tpv0107_wellknown.py` | `test_bdd_18_unknown_wellknown_subpath_not_treated_as_entry_slug` | BDD-18 | 未知 `.well-known/*` 在设/未设 master key 下双 `Accept` 均 404 且无 `"Entry not found"` |
| `test_tpv0107_wellknown.py` | `test_bdd_19_wellknown_routes_registered_before_spa_catchall` | BDD-19 | `.well-known/*` 路由索引严格小于 `serve_spa_catchall` |
| `test_tpv0107_wellknown.py` | `test_bdd_43_spa_routes_settings_and_oauth_authorize_return_html` | BDD-43, #6 | `/settings` 与 `/oauth/authorize` 在双 `Accept` 下均返 `200 text/html` |

## 3. 自检结果

- **红灯实跑**：`cd backend && timeout 300s .venv/bin/python -m pytest tests/test_tpv0107_*.py --tb=short -q` → **55 failed, 0 passed, 0 error, 0 skipped**（0 collection error，全部为纯 `AssertionError`，输出无 `ModuleNotFoundError` / `Traceback`）。
- **平台假设检查**：`check-platform-assumptions.py` 对 8 个新文件实测 **0 命中**（exit 0）。
- **Ruff lint**：`.venv/bin/ruff check tests/test_tpv0107_*.py` → **All checks passed!**（exit 0）。
