---
phase: P3
task_id: TPV0107
type: test-cases
parent: P2-design.md
trace_id: TPV0107-P3-test-cases-20261129
status: ready
created: '2026-11-29'
agent: test-designer
test_code_dir: backend/tests/
prod_touched: false
---

# P3-test-cases — TPV0107 统一访问认证与 MCP 授权体系 TDD 测试用例汇总

> `[PROD_NOT_TOUCHED]` 本文件为 TPV0107 P3 阶段的唯一权威汇总门禁文件，合并 `P3-test-cases-backend.md`、`P3-test-cases-frontend.md`、`P3-test-cases-mcp.md` 三份分包清单，并对照 `P1-requirements.md`（`BDD-1`–`BDD-45`）与 `P2-review.md`（§4 8 项交接清单）完成 1:1 全局追溯。全程未修改任何生产 `.py` / `.ts` / `.vue` 代码，未触碰 `:8080` / `~/.peekview/` / pipx。

## 1. 三端测试代码目录与文件清单

本任务跨三端（Backend / Frontend / MCP Server），机器门禁字段 `test_code_dir` 声明为主包目录 `backend/tests/`，三端全部新增测试代码路径如下：

1. **Backend（Python / pytest，主干测试目录 `backend/tests/`）**：8 个新建文件，48 个测试函数（含参数化展开共 **55** 个用例）：
   - `backend/tests/test_tpv0107_credential.py`（`b1`，10 用例）
   - `backend/tests/test_tpv0107_grant_protocol.py`（`b2`，6 用例）
   - `backend/tests/test_tpv0107_access_decision.py`（`b3–b6`、`b9`、`b10`，9 用例）
   - `backend/tests/test_tpv0107_fitness.py`（`b3`，6 用例）
   - `backend/tests/test_tpv0107_oauth_as.py`（`b7`、`b9`，4 用例）
   - `backend/tests/test_tpv0107_oauth_lifecycle.py`（`b8`，5 用例）
   - `backend/tests/test_tpv0107_csrf.py`（`b8`，4 用例）
   - `backend/tests/test_tpv0107_wellknown.py`（`b8`、`b10`，4 函数参数化展开为 11 用例）
   - 既有基线探针（`BDD-1` 复用，受 git 跟踪）：`scripts/probe-runtime-baseline.py`
2. **Frontend（Vue 3 / Vitest + Playwright E2E，`frontend-v3/`）**：4 个新建文件（Vitest **19** 个红灯用例 + Playwright **16** tests）：
   - `frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts`（`b13`，3 用例，独立于既有 `ConfirmDialog.spec.ts`）
   - `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（`b13`，7 用例）
   - `frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`（`b12`，9 用例）
   - `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`（`b12`–`b14`，8 个 E2E 用例 × `chromium` / `Mobile Chrome` = 16 tests）
3. **MCP Server（Node.js / Vitest，`packages/mcp-server/tests/`）**：1 个新建文件（**16** 个红灯用例）：
   - `packages/mcp-server/tests/tpv0107_oauth.test.ts`（`b11-mcp`，16 用例；P4 落实时须同步纳入 `packages/mcp-server/package.json` 的 `test:unit` 脚本清单）

## 2. 全局 BDD-1..45 1:1 映射总表

> 核对范围：`P1-requirements.md` §3.1–§3.13 共 **45** 条验收条件（`BDD-1` 至 `BDD-45`），全部 45 个编号 100% 覆盖。其中 `BDD-1` 对应 P1 已入库且跑通的基线探针 `scripts/probe-runtime-baseline.py`（不伪造红灯）；`BDD-2` 至 `BDD-45` 均已落成可执行自动化红灯用例。

| BDD 编号 | P1 验收要点摘要 | 端 / 载体 | 对应测试文件与函数 / 用例名 | 当前状态（P3） |
| :--- | :--- | :--- | :--- | :--- |
| BDD-1 | 现状基线探针可复跑，区分运行时可观测项与静态事实 A1–A13（19 断言） | 基线探针 | `scripts/probe-runtime-baseline.py`（P1 已入库实跑 exit 0） | 既有探针（不造假红灯） |
| BDD-2 | 4 凭证态 × 3 资源 × 4 路径 = 48 格状态码矩阵（含 `[BASELINE_CHANGE]` team write/delete=404 与双 master key delete 列） | Backend | `backend/tests/test_tpv0107_access_decision.py::test_bdd_2_48_cell_matrix_and_allow_local_delete_preserved` | 红灯 |
| BDD-3 | L1–L4 四层职责唯一验证位置定位，L2 与 L3 不合并；`decide()`/`classify()` 全局唯一、`user_permission` + `team_owner` + `archived` 与 `<AUTHZ-SPEC>` 不变量 | Backend | `backend/tests/test_tpv0107_access_decision.py::test_bdd_3_user_permission_team_owner_and_archived_five_subjects`；`backend/tests/test_tpv0107_fitness.py::test_bdd_3_l4_decide_unique_and_scattered_checks_removed`、`test_bdd_3_classify_unique_and_looks_like_jwt_removed`、`test_bdd_3_security_invariants_and_zero_expired_status` | 红灯 |
| BDD-4 | 六元实体关系（User/Credential/Client/Grant/Scope/Resource）四问唯一无冲突 | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_4_authz_model_doc_six_entities_four_questions` | 红灯 |
| BDD-5 | 关系模型覆盖仓库全部四类凭证/授权实体，含 `EntryShare` / share token | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_5_entry_share_adapter_grant_protocol_and_lifecycle` | 红灯 |
| BDD-6 | 跨资源 `audience` 使用被拒绝且拒绝响应同构不泄露目标存在性 | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_6_cross_resource_audience_token_rejected_without_oracle` | 红灯 |
| BDD-7 | 需凭证路径对错签名、过期、畸形三类无效凭证均返 `401` 可区分信号 | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_7_auth_required_endpoint_distinguishes_invalid_credentials` | 红灯 |
| BDD-8 | 允许匿名路径不因可区分改造改变既有行为，私有资源保持 404 防枚举 | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_8_anonymous_endpoints_unchanged_with_invalid_credentials` | 红灯 |
| BDD-9 | 错签名/过期/错 `aud`/错 `iss` 的 OAuth Token 访问需凭证路径均返 401，不静默降级为匿名 | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_9_invalid_oauth_token_never_downgrades_to_anonymous` | 红灯 |
| BDD-10 | 四类凭证无歧义识别；Cookie 与 Header 判别失败时不强行验证且不产生 5xx | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_10_classify_module_and_four_credential_kinds`、`test_bdd_10_classify_failure_never_downgrades_cookie_and_headers` | 红灯 |
| BDD-11 | API Key 全生命周期可用（创建→鉴权 200→列表无明文→撤销→401）及可选 `scopes` 列 | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_11_apikey_full_lifecycle_and_optional_scopes_column` | 红灯 |
| BDD-12 | API Key 权限等价边界（含 admin `pv_` 全权为已接受风险，非跨用户越权）文档与测试覆盖 | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_12_apikey_admin_full_privilege_boundary_and_doc` | 红灯 |
| BDD-13 | 网站登录/会话生命周期保留且行为不变（`typ="session"`、`aud="peekview-api"`、登出 204 后 Cookie 失效） | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_13_website_login_session_lifecycle_and_claims` | 红灯 |
| BDD-14 | 用户禁用后旧 JWT、旧 `pv_` 及重新登录均 401（回归护栏） | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_14_disabled_user_session_and_apikey_rejected` | 红灯 |
| BDD-15 | 现有登出与改密对已签发无状态 JWT 的失效语义缺口在 `docs/architecture/authz-model.md` 显式记录 | Backend | `backend/tests/test_tpv0107_credential.py::test_bdd_15_logout_and_password_change_gap_documented` | 红灯 |
| BDD-16 | `.well-known` 端点在 `Accept: */*` 下（设/未设 master key 双配置）均返 2xx JSON | Backend | `backend/tests/test_tpv0107_wellknown.py::test_bdd_16_17_wellknown_oauth_metadata_both_master_key_configs` | 红灯 |
| BDD-17 | `.well-known` 端点在 `Accept: application/json` 下（双配置）返 2xx JSON，不落 `"Entry not found"` | Backend | `backend/tests/test_tpv0107_wellknown.py::test_bdd_16_17_wellknown_oauth_metadata_both_master_key_configs` | 红灯 |
| BDD-18 | 未知 `.well-known` 子路径（双配置 × 双 `Accept`）均返 404 且无 `"Entry not found"` | Backend | `backend/tests/test_tpv0107_wellknown.py::test_bdd_18_unknown_wellknown_subpath_not_treated_as_entry_slug` | 红灯 |
| BDD-19 | 新增 `.well-known` 路由注册索引严格先于 `serve_spa_catchall` 与短链 catch-all | Backend | `backend/tests/test_tpv0107_wellknown.py::test_bdd_19_wellknown_routes_registered_before_spa_catchall` | 红灯 |
| BDD-20 | 四类撤销（API Key / OAuth Grant / 用户禁用 / Client 禁用）在同一请求序列内立即生效拒访问 | Backend | `backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_20_four_revocation_types_take_effect_immediately` | 红灯 |
| BDD-21 | 撤销延迟测量脚本 `scripts/measure-revocation-latency.py --json` 输出方法/实测值/环境三字段 | Backend | `backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_21_revocation_latency_script_outputs_method_value_environment` | 红灯 |
| BDD-22 | Grant 撤销前后差分表 0 个 `拒绝→放行` 残留格，且不改变无关凭证放行 | Backend | `backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_22_revocation_differential_table_no_stale_allow` | 红灯 |
| BDD-23 | 篡改 `aud` / `iss`、超 Grant `scope`、空/缺失 `scope` 四种变体全部被拒 | Backend | `backend/tests/test_tpv0107_oauth_as.py::test_bdd_23_tampered_aud_iss_scope_and_empty_scope_rejected` | 红灯 |
| BDD-24 | OAuth 默认关闭（0 路由 0 AS 表、OpenAPI 保持 58 项操作），既有全部功能无副作用可用 | Backend | `backend/tests/test_tpv0107_oauth_as.py::test_bdd_24_26_27_oauth_disabled_default_and_single_app_adapter`；`backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_24_oauth_disabled_openapi_keeps_58_operations_and_existing_flows` | 红灯 |
| BDD-25 | OAuth 启用在无外网隔离下完成 PKCE S256 全链路与 refresh 轮换重放吊销 | Backend | `backend/tests/test_tpv0107_oauth_as.py::test_bdd_25_pkce_s256_refresh_rotation_and_offline_isolation` | 红灯 |
| BDD-26 | AS 代码边界独立，`auth.py` 零 OAuth/AS/Grant 逻辑且委托 `credential.classify` | Backend | `backend/tests/test_tpv0107_fitness.py::test_bdd_26_auth_py_isolated_from_oauth_and_uses_classify`；`backend/tests/test_tpv0107_oauth_as.py::test_bdd_24_26_27_oauth_disabled_default_and_single_app_adapter` | 红灯 |
| BDD-27 | AS 不新增部署单元（端口、进程、容器数不变，同 FastAPI app 条件装配） | Backend | `backend/tests/test_tpv0107_oauth_as.py::test_bdd_24_26_27_oauth_disabled_default_and_single_app_adapter` | 红灯 |
| BDD-28 | AS 状态三表对 `users` 无 `CASCADE` 外键；删 `users` 行后 AS 行仍存且请求返 401 | Backend | `backend/tests/test_tpv0107_oauth_as.py::test_bdd_28_as_tables_no_foreign_keys_and_user_delete_preserves_rows` | 红灯 |
| BDD-29 | `docs/architecture/authz-model.md` 含 58 API × 6 MCP 工具风险对照表并推出 4 类粗粒度 scope | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_29_authz_model_doc_58_api_by_6_mcp_risk_table` | 红灯 |
| BDD-30 | I1 交集非并集：Scope 不扩大用户资源权限（含反例对照及禁授端点/Container 约束） | Backend | `backend/tests/test_tpv0107_access_decision.py::test_bdd_30_scope_never_escalates_user_resource_permission`、`test_z1_forbidden_endpoints_reject_full_scope_admin_oauth_token`、`test_z2_z4_container_three_layer_status_and_four_branches` | 红灯 |
| BDD-31 | I2 缺省拒绝：`scopes` 9 态归一矩阵确保 `OAUTH` 缺失/空 scope 全拒（含反例对照） | Backend | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_31_normalize_scopes_9_state_matrix` | 红灯 |
| BDD-32 | I3 L4 不被 L2 短路：admin + read scope 访问非成员 team entry 五操作均 404，`resource_policy.py` 零 `is_admin` | Backend | `backend/tests/test_tpv0107_access_decision.py::test_bdd_32_admin_and_read_scope_never_short_circuit_team_l4`；`backend/tests/test_tpv0107_fitness.py::test_bdd_32_resource_policy_zero_is_admin_and_user_permission_unique` | 红灯 |
| BDD-33 | MCP 侧与后端使用同一套凭证判别口径（`src/credential.ts` 判别 `pv_`/`at_`/JWT/非法串并拒降级） | MCP | `packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-33-1`、`BDD-33-2`、`BDD-33-3` | 红灯 |
| BDD-34 | MCP Server 不原样转发客户端原始凭证至下游 API 与 `/auth/me` | MCP | `packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-34-1`、`BDD-34-2`、`BDD-34-3` | 红灯 |
| BDD-35 | MCP 工具调用不绕过后端 L2/L4 拒绝（403/404 拒绝语义与后端一致透传） | MCP | `packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-35-1`、`BDD-35-2`、`BDD-35-3`、`BDD-35-4` | 红灯 |
| BDD-36 | Streamable HTTP MCP 通过 OAuth 全链路（401 PRM challenge、RFC 9728、SDK provider、`initialize → tools/call`） | MCP | `packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-36-1`、`BDD-36-2`、`BDD-36-3`、`BDD-36-4` | 红灯 |
| BDD-37 | STDIO 不作为验收条件（`oauthEnabled` 默认关闭、仅用 `StreamableHTTPServerTransport` 无 `StdioServerTransport`） | MCP | `packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-37-1`、`BDD-37-2` | 红灯 |
| BDD-38 | 存量 `pv_`（`Bearer` / `X-API-Key`）与无 `typ`/`aud` 旧 JWT 在设/未设 master key 及 MCP OAuth 关闭下全兼容 | Backend + MCP | `backend/tests/test_tpv0107_credential.py::test_bdd_38_legacy_jwt_and_pv_carriers_under_both_master_key_configs`；`packages/mcp-server/tests/tpv0107_oauth.test.ts` → `BDD-37-2` | 红灯 |
| BDD-39 | 读、写、删除、下载四类路径各有允许与拒绝双向用例（4 允许 + 4 拒绝） | Backend | `backend/tests/test_tpv0107_access_decision.py::test_bdd_39_read_write_delete_download_allow_and_deny_pairs` | 红灯 |
| BDD-40 | 已授权应用列表展示 2 条（名称/scope/时间），悲观撤销后变 1 条且原 token 被拒、失败回滚 | Frontend | `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（7 cases）；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_40_authorized_apps_list_and_revoke` | 红灯 |
| BDD-41 | 桌面（1280×800 `.desktop-only`）与移动（390×844 / 393×727 / 360px `.mobile-only`）均可达、无横向溢出、触摸目标 ≥44px 且撤销一致 | Frontend | `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（SettingsView 集成）；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_41_desktop_authorized_apps_reachable_and_no_overflow`、`test_bdd_41_mobile_authorized_apps_reachable_touch_44px_and_revoke` | 红灯 |
| BDD-42 | 授权确认页七态（`data-consent-state`）、DOM 视觉契约、拒绝不建 Grant/Token、同意建 Grant/Token、`ConfirmDialog` Escape | Backend + Frontend | `backend/tests/test_tpv0107_csrf.py::test_bdd_42_consent_context_and_deny_creates_no_grant`、`test_bdd_42_consent_approve_creates_grant_and_consumes_csrf_once`；`frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts`（3 cases）；`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_42_consent_deny_creates_no_grant_then_approve_creates_grant_and_visual_contract`、`test_bdd_42_consent_seven_states_observable_via_data_consent_state` | 红灯 |
| BDD-43 | `/settings` 与 `/oauth/authorize` 在双 `Accept` 下均返 `200 text/html`，路由位于 `/:slug` 之前且入 `FRONTEND_ROUTES` | Backend + Frontend | `backend/tests/test_tpv0107_fitness.py::test_bdd_43_frontend_routes_contains_settings_and_oauth_authorize`；`backend/tests/test_tpv0107_wellknown.py::test_bdd_43_spa_routes_settings_and_oauth_authorize_return_html`；`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_43_spa_routes_dual_accept_return_html_not_entry_slug` | 红灯 |
| BDD-44 | 按文档 `make debug-seed` 预置 `client_id='mcp'` 后浏览器授权，设置页呈现非空授权记录（含 `allow_public_clients` 配置校验） | Backend + Frontend | `backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_44_admin_oauth_clients_idempotency_and_public_client_config`；`frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（空态反向基线）；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_44_seed_mcp_client_and_authorize_yields_non_empty_settings` | 红灯 |
| BDD-45 | 授权确认端点拒绝缺/错 `X-CSRF-Token` 与跨源 `Origin`/`Referer`（携带 Cookie 亦拒且 0 Grant），反向对照同源+合法 Token 成功 | Backend + Frontend | `backend/tests/test_tpv0107_csrf.py::test_bdd_45_rejects_missing_or_tampered_csrf_token_with_reverse_control`、`test_bdd_45_rejects_cross_origin_and_cross_referer_even_with_cookie_and_token`；`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`（`X-CSRF-Token` 头契约）；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_45_consent_rejects_missing_csrf_and_cross_origin_without_grant` | 红灯 |

## 3. `P2-review.md` §4 交接清单（8 项）逐项落点表

| # | `P2-review.md` §4 交接要点 | 落点测试文件与函数 / 用例 | 覆盖核查 |
| :--- | :--- | :--- | :--- |
| 1 | Z1 全集禁授端点 OAuth 阻断红灯（`§6 #20`）：admin 全 4 scope OAuth token 调 16+3 禁授端点返 403；`SESSION_JWT`/`pv_` 删 key 仍正常 | `backend/tests/test_tpv0107_access_decision.py::test_z1_forbidden_endpoints_reject_full_scope_admin_oauth_token` | 已落实 |
| 2 | Z2 / Z4 `Container` 三层失败状态码（L3→401 / L2→403 / L4→422）与四分支红灯（`§6 #20`）：非成员、未知 `team_id` 不折叠为 `None`、个人建 entry 201、匿名传 `team_id` 422 | `backend/tests/test_tpv0107_access_decision.py::test_z2_z4_container_three_layer_status_and_four_branches` | 已落实 |
| 3 | Z3 / N10 / R11 与五类资源形状红灯（`§6 #12c, #20`）：5 类 `resource.kind`、`decide(..., None)` 限 4 端点、N10 非 owner 成员 200、admin 非成员 team 5 操作 404、R11 admin+`?share=` 404 | `backend/tests/test_tpv0107_access_decision.py::test_z3_n10_r11_five_resource_kinds_and_share_admin_team` | 已落实 |
| 4 | X1–X4 单一来源、归一矩阵、分档与适应度红灯（`§6 #1–#12d, #19`）：9 态归一、`user_permission` + `team_owner` + `archived`、`decide()`/`classify()`/`user_permission()` 唯一定义、`auth.py` 零 AS、`resource_policy.py` 零 `is_admin`、`security/` 零 `'expired'`、`<AUTHZ-SPEC>` 不变量 I-A/I-B/I-C | `backend/tests/test_tpv0107_grant_protocol.py::test_bdd_31_normalize_scopes_9_state_matrix`；`backend/tests/test_tpv0107_access_decision.py::test_bdd_3_user_permission_team_owner_and_archived_five_subjects`、`test_bdd_32_admin_and_read_scope_never_short_circuit_team_l4`；`backend/tests/test_tpv0107_fitness.py` 全 6 个函数（注：P4/P5 同步复跑 `.agate-tmp/p2-arch-r3/verify_spec_derived.py` 12 项 CHECK） | 已落实 |
| 5 | 路由归属、`§7.4` C1–C5 与前端七态 / Escape / Seed 红灯（`§6 #5, #8, #13–#18`）：`.well-known/*` 双配置三 Accept 及顺序、`admin/oauth/clients` 3 端点及 58 业务 API 口径、`create_entry` 保留字派生守卫、`data-consent-state` 七态、双视口、`ConfirmDialog` Escape、`seed-debug` | `backend/tests/test_tpv0107_wellknown.py`（全 4 函数 / 11 用例）；`backend/tests/test_tpv0107_fitness.py::test_bdd_43_frontend_routes_contains_settings_and_oauth_authorize`；`backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_44_admin_oauth_clients_idempotency_and_public_client_config`、`test_bdd_24_oauth_disabled_openapi_keeps_58_operations_and_existing_flows`；`backend/tests/test_tpv0107_access_decision.py::test_c4_c5_create_entry_reserved_slug_guard_derived_from_frontend_routes`；`frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts`；`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`；`frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` | 已落实 |
| 6 | W-2 / W-9 与 r1 旧文绕行：按 `## UI 设计` `:1578-1605` 权威口径（`/oauth/authorize` 归 SPA 返 `text/html`，`/api/v1/oauth/consent-context` 与 `/api/v1/oauth/authorize/consent` 归 AS 返 JSON） | `frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_43_spa_routes_dual_accept_return_html_not_entry_slug`、`test_bdd_45_consent_rejects_missing_csrf_and_cross_origin_without_grant`；`backend/tests/test_tpv0107_csrf.py`；`backend/tests/test_tpv0107_wellknown.py`（文档遗留旧文由 P4 / P7 清理） | 已落实 |
| 7 | W-8 `api/oauth.ts` 形状契约对齐：`listGrants()` 返回 `{ grant_id, client_id, client_name, scopes, created_at }`；`OAuthConsentView.vue` 将 `route.query` 7 个 OAuth 参数原样透传 `getConsentContext()`；`submitConsent` 携带 `X-CSRF-Token` | `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（`api/oauth.ts` 契约用例）；`frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`（`W-8 / BDD-45` 与 `W-8` 透传用例）；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_40_authorized_apps_list_and_revoke`、`test_bdd_45_consent_rejects_missing_csrf_and_cross_origin_without_grant` | 已落实 |
| 8 | `allow_public_clients` 与 `seed-debug.py` 协同（`b8` / `b14`）：验证 `allow_public_clients=False` 默认拒绝 public client 注册，`allow_public_clients=True` 支持 `seed-debug.py` 幂等预置 `client_id='mcp'` 并完成浏览器授权 | `backend/tests/test_tpv0107_oauth_lifecycle.py::test_bdd_44_admin_oauth_clients_idempotency_and_public_client_config`；`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts::test_bdd_44_seed_mcp_client_and_authorize_yields_non_empty_settings` | 已落实 |

## 4. 强制规范声明

### 4.1 创建型测试清理钩子规范

1. **后端隔离清理**：全部 8 个新建 pytest 文件通过 `backend/tests/conftest.py::isolate_config_file`（`autouse=True`）及 `tmp_path` 隔离数据目录与 SQLite 数据库，绝不写入 `~/.peekview/` 或访问 `:8080`。
2. **Playwright E2E 资源清理队列**：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 严格遵循「创建即注册、测试结束无条件删除、接受 200/204/404 为已清理」契约：
   - 维护 `cleanupQueue`（`clientIds` / `grantIds` / `slugs`）；
   - `test.afterEach` 无条件执行 `runCleanup()`，依次调用 `DELETE /api/v1/auth/oauth/grants/{id}`、`DELETE /api/v1/admin/oauth/clients/{id}`、`DELETE /api/v1/entries/{slug}`，不因前置请求非 2xx 中止后续清理；
   - 每次删除显式断言状态码落入 `[200, 204, 404]`，保障 debug 实例（`:8888`）无残留污染。

### 4.2 双视口截图目录规范

- **证据落盘目录**：`agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/evidences/`
- **固定文件名（B3 规范）**：
  - `desktop_1280x800.png`（由 `test_bdd_41_desktop_authorized_apps_reachable_and_no_overflow` 在 `1280×800` 桌面视口产出）
  - `mobile_390x844.png`（由 `test_bdd_41_mobile_authorized_apps_reachable_touch_44px_and_revoke` 在 `390×844` 移动视口产出，并额外验证 Pixel 5 `393×727` 与最小宽 `360×740` 无横向溢出及 `.revoke-btn` 高度 ≥ 44px、`opacity === '1'`）

## 5. 红灯验证与平台假设扫描汇总

以下数据均为主 Agent 及各分包 `test-designer` 在工作区实跑所得：

| 检查项 | 执行范围 / 命令 | 实测结果 | 结论 |
| :--- | :--- | :--- | :--- |
| Agate TDD 红灯门禁 | `check-tdd-red.py agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization` | **exit 0**（`TDD_CHECK: red-light`） | PASS（真红灯） |
| 平台假设扫描 | `check-platform-assumptions.py backend/tests/test_tpv0107_*.py` | **exit 0**（0 命中） | PASS |
| Backend 新建 TDD 套件 | `cd backend && .venv/bin/python -m pytest tests/test_tpv0107_*.py` | **55 failed / 0 passed / 0 error**（纯 `AssertionError`，0 `ModuleNotFoundError`） | 真红灯就绪 |
| Backend Ruff lint | `cd backend && .venv/bin/ruff check tests/test_tpv0107_*.py` | **All checks passed**（exit 0） | PASS |
| Frontend Vitest 新建套件 | `ConfirmDialog.escape.spec.ts`、`AuthorizedAppsTab.spec.ts`、`OAuthConsentView.spec.ts` | **19 failed / 0 error**（既有 `ConfirmDialog.spec.ts` **14 passed**） | 真红灯就绪 |
| Frontend Typecheck & E2E 清单 | `vue-tsc --noEmit`；`npx playwright test --list e2e/tpv0107-auth-oauth.spec.ts` | `vue-tsc` **exit 0**；E2E 列出 **16 tests**（8 用例 × 2 project） | 就绪 |
| MCP Vitest 新建套件 | `cd packages/mcp-server && npx vitest run tests/tpv0107_oauth.test.ts` | **16 failed / 0 error**（既有 unit **18 files / 278 passed**） | 真红灯就绪 |
