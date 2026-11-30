---
phase: P4
task_id: TPV0107
type: implementation
parent: P2-design.md
trace_id: TPV0107-P4-20261129
status: done
created: '2026-11-29'
agent: implementer
implementation_dir: backend/peekview/
prod_touched: false
---

# P4-implementation — TPV0107 PeekView 统一认证与 MCP 授权体系建设

> 本文是 P4 阶段的**汇总归档产出**：把 `dispatch_plan` 的 15 个批次（`b1`–`b14`）由各批 implementer 落地的实现，
> 汇总为单一 P4 正式产出，声明 `implementation_dir`，并登记全部 `[DESIGN_GAP]`、偏离与既有测试更新。
> **本文不产生任何新的代码改动**——改动面以 git 真实状态为唯一依据（见 §2 与 §9 的口径声明）。

[PROD_NOT_TOUCHED] 本阶段全程未触碰生产 `:8080` 服务、未写 `~/.peekview/`、未做 pipx 安装/升级、未用 CLI 创建测试
entry、未对生产数据库执行任何 `sqlite3` 操作。全部测试与探针使用 `PEEKVIEW_DEBUG_MODE=1` + 显式
`PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH` 指向 `tmp_path` / `tempfile.TemporaryDirectory()` 的隔离实例。

---

## 1. 后端实现落点（`implementation_dir`）

`implementation_dir: backend/peekview/` —— 本任务的核心实现目录。四层授权模型（L1–L4）的单一入口全部落在其下的
`security/` 子包，OAuth 授权服务器（AS）全部落在其下的 `oauth/` 子包；`auth.py` 内零 AS 代码（BDD-26）。

跨包改动（`packages/mcp-server/`、`frontend-v3/`、`docs/`、`scripts/`）按 P2 `packages:` 声明分列于 §3，
不改变 `implementation_dir` 的单一声明值。

---

## 2. 批次完成表（15 批）

口径：`实际改动文件` 取自 git 真实改动面（`git diff HEAD --numstat`）与各批 `P4-progress-b*.md` 的交集核对结果；
`批级 tests_filter 实测` 只从 `P4-evidence/{batch}.log` 机械摘录 `exit_code`，**不做二次推断**。
`P4-evidence/` 未覆盖的 6 批（`b7`/`b8`/`b10`/`b12`/`b13`/`b14`）如实标注"无批级日志"，其验证依据改由 §8 的全量基线承担。

| # | 批 `id` | 交付能力 | 实际改动文件 | 批级 `tests_filter` 实测 |
|---|---|---|---|---|
| 1 | `b1-credential-typing` | 任一凭证可被无歧义识别为唯一类型，判别失败即匿名、不降级 | **新** `security/__init__.py`、`security/credential.py`；**改** `auth.py`、`api/_shared.py`、`tests/test_t082_dedup.py`（获准迁移） | `exit_code: 1`（`expected_red` 4 条已声明，`failed_tests: []`）；批级时点其他批未完成 |
| 2 | `b2-grant-protocol-l2` | L2 唯一实现：`credential_limit()` + `Grant` 协议（含 share adapter）；58×6 对照表落文档 | **新** `security/grant_model.py`、`security/credential_limit.py`、`docs/architecture/authz-model.md` | `exit_code: 0` |
| 3 | `b3-access-decision-core` | `decide()` = L3∧L2∧L4 的唯一实现（含 I1–I3 + admin 位置） | **新** `security/user_permission.py`、`security/resource_policy.py`、`security/access_decision.py` | `exit_code: 1`（`expected_red` = 等待 b4/b5/b6/b8/b10 接线的 HTTP 用例） |
| 4 | `b4-converge-entry` | entry 域全部访问判定走 `decide()`（含 `can_read_entry`、delete 三连判、`?share=` 分支） | **改** `services/entry_service.py`、`api/entries.py`、`tests/test_share_team.py`（Q16 裁决同步） | `exit_code: 0` |
| 5 | `b5-converge-files-share` | 文件下载域 + share 域判定走 `decide()`（含 `files.py` 直接调用点） | **改** `api/files.py`、`services/share_service.py`。（`api/shares.py` 当时未改，**已于 P4 期间由 `p4-l2fix` 补齐 4 处 credential 透传**——见 §5.4 的 `[CORRECTION]`） | `exit_code: 0` |
| 6 | `b6-converge-team-apikey` | team 域 + apikey 域判定走 `decide()`；`ApiKey.scopes` 有消费方 | **改** `services/team_service.py`、`services/apikey_service.py`、`api/apikeys.py`。（`api/teams.py` 当时未改，**已于 P4 期间由 `p4-l2fix` 补齐 9 处 credential 透传**——见 §5.4 的 `[CORRECTION]`） | `exit_code: 0` |
| 7 | `b7-oauth-core` | AS 协议核心可用：Starlette 适配层 + grant + 有状态 token store | **新** `oauth/__init__.py`、`oauth/store.py`、`oauth/grants.py`、`oauth/starlette_adapter.py` | **无批级日志**（`P4-evidence/b7-*.log` 不存在）；见 §8 |
| 8 | `b8-oauth-surface` | AS 对外面完成：授权/令牌/撤销端点 + `.well-known` + CSRF + admin client 管理端点 | **新** `oauth/csrf.py`、`oauth/wellknown.py`、`oauth/server.py` | **无批级日志**；见 §8 |
| 9 | `b9-schema-config` | 四表 + `ApiKey.scopes` 幂等迁移；`PeekOAuth` 配置（默认关闭） | **改** `models.py`、`database.py`、`config.py` | `exit_code: 0` |
| 10 | `b10-main-wiring` | `create_app` 条件装配 + 中间件放行面 + `.well-known` 排序 + `FRONTEND_ROUTES` | **改** `main.py`、`api/auth.py`、`backend/pyproject.toml`（加 `authlib>=1.3.0`） | **无批级日志**；见 §8 |
| 11 | `b11-mcp` | MCP 侧判别与后端一致，且不再透传客户端凭证 | **新** `packages/mcp-server/src/credential.ts`、`oauth-provider.ts`；**改** `client.ts`、`config/file.ts`、`config/merge.ts`、`index.ts`、`server.ts` | `exit_code: 0`（`npx vitest run tests/tpv0107_oauth.test.ts`，16 passed） |
| 12 | `b12-frontend-consent` | 授权确认页可用：同意→有 grant / 拒绝→无 grant；七态全部可观测 | **新** `frontend-v3/src/api/oauth.ts`、`views/OAuthConsentView.vue`；**改** `router.ts` | **无批级日志**（其 `tests_filter` 为 `make debug-test` 的 E2E，归 P5/P6）；见 §8 |
| 13 | `b12b-revocation-metrics` | 撤销延迟测量脚本可执行并输出四类撤销的「方法/实测值/环境」三字段（BDD-21） | **新** `scripts/measure-revocation-latency.py` | `exit_code: 0`（`test_bdd_21`） |
| 14 | `b13-frontend-settings` | 「已授权应用」可查看并撤销（桌面 tabs + 移动堆叠）；`ConfirmDialog` 取得 Escape 关闭能力 | **新** `frontend-v3/src/components/settings/AuthorizedAppsTab.vue`；**改** `views/SettingsView.vue`、`components/ConfirmDialog.vue` | **无批级日志**；见 §8 |
| 15 | `b14-e2e-docs` | 端到端 spec 全绿 + 部署文档四章 + `seed-debug.py` 造首个 OAuth client | E2E spec `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`（16 tests，P3 批创建）；**`docs/process/oauth-deployment.md` 与 `scripts/seed-debug.py` 的 `seed_oauth_client()` 已由主 Agent 补齐**（原 b14 subagent 未产出，见 §2.1 更正） | **无批级日志**；两项缺口已闭合 |

### 2.1 `b14-e2e-docs` 的两项缺失产出 —— **已由主 Agent 补齐（本节原判定已过时）**

> **[CORRECTION 2026-11-29，主 Agent]**：本节最初记录「`oauth-deployment.md` 不存在、`seed-debug.py` 零 OAuth 改动」，
> 该判定在撰写时成立，但**随后已由主 Agent 亲自补齐**（`b14` 原 subagent 未产出这两项）：
> - **新建** `docs/process/oauth-deployment.md`（配置 / 迁移 / 升级 / 运维 / 回滚 / 排障 / 安全注意 七章，含 §3.2「如何产生 ≥1 条授权记录」的可执行 seed 步骤、§4.0 MCP `MCP_OAUTH_*` 配置）
> - **修改** `scripts/seed-debug.py`：新增 `seed_oauth_client()`，以 alice（首用户自动 admin）身份幂等 `POST /api/v1/admin/oauth/clients` 预置 `client_id='mcp'`（公共 PKCE 客户端）；403 输出 SKIP。
>
> ⇒ `P2 §6 #16` 的前置条件已具备。下方原始分析保留作为"当时的实测记录"。

按 `dispatch_plan`，`b14` 的 `output` 为 3 项。当时的实测结果：

| P2 声明产出 | 实测 | 证据 |
|---|---|---|
| `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` | **存在**（672 行，16 tests） | 由 P3 红灯批创建，入库于 `9c59ad16`（P3 commit）。作为 b14 产出成立（P2 `§8` 已约定"`tests/test_tpv0107_*.py` 由对应批与其实现同批创建"的同类做法） |
| `docs/process/oauth-deployment.md` | **不存在** | `find . -name "oauth-deployment*"` 零命中；`git log --all --diff-filter=AD -- docs/process/oauth-deployment.md` 零输出 ⇒ 从未创建 |
| `scripts/seed-debug.py`（新增"造 OAuth client"段） | **未改动** | `git status --short scripts/seed-debug.py` 空；`grep -ci oauth script/seed-debug.py` = **0**；该文件最近一次提交为 `32e952da`（本任务之前） |

**影响（可判定，非推测）**：
- **BDD-44 不可执行**。`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts:508` 的
  `test_bdd_44_seed_mcp_client_and_authorize_yields_non_empty_settings` 断言
  `clients.some((c) => c.client_id === 'mcp')` 为 true，前置依赖"`make debug-seed` 后 `oauth_clients` 表含
  `client_id='mcp'`"（P2 `§6 #16` 原文）。全仓 `grep -rn "admin/oauth/clients"` 的非测试命中只有
  `backend/peekview/oauth/server.py`（端点定义本身）与 `scripts/measure-revocation-latency.py`（探针），
  **无任何 seed/初始化路径产生 `client_id='mcp'`**。
- **P2 `§6 #16` 判定为"未达成"**（见 §6 对照表）。P2 `§7.4` 给 b8 的 admin client 端点已交付，
  `§6 #16` 缺失的只有 b14 的 seed 段与部署文档两处。
- **orchestrator-log 已记录该状态**：`[VERIFY] 15 批全部落地：… b14(e2e/docs 待 P6)`——即主 Agent
  已知 b14 的 e2e/docs 部分待补，本表如实转述，不将其计入"已完成"。

**本汇总角色不做修复**：按派发约束，本次只创建本文档，不改代码/脚本/测试。该缺口需主 Agent 裁决
（补派 b14 剩余产出，或在 P5/P6 阶段以其他方式闭合）。

---

## 3. 改动清单（按包分组）

口径：`git diff HEAD --numstat` 与 `git ls-files --others --exclude-standard` 取并集，排除 `agate-workspace/`
（任务记录，属流程产物而非本任务实现）。**共 52 个文件（21 新增 / 31 修改），+7289 / −525 行。**

### 3.1 `peekview`（后端源码，28 个 = 14 新 + 14 改）

**新增（14）**

| # | 文件 | 一句话职责 |
|---|---|---|
| 1 | `security/__init__.py` | `security/` 子包导出面 |
| 2 | `security/credential.py` | L1 唯一判别入口 `classify()` + `Credential`/`CredentialKind`/`CREDENTIAL_PREFIXES`；判别失败返回 `None` 不降级；`resolve_external_token()` 钩子接 `at_` |
| 3 | `security/grant_model.py` | `GrantProtocol`/`GrantState`/`GrantLifecycle.check()` 唯一生命周期判定；`EntryShareAdapter` 把既有 `EntryShare` 对齐为窄而完整的 Grant |
| 4 | `security/credential_limit.py` | L2：`ALL_SCOPES`/`ACTION_TO_SCOPE`/`required_scope()`/`normalize_scopes()`/`credential_limit()`；`require_non_oauth_auth` 依赖作为禁授端点统一阻断出口 |
| 5 | `security/user_permission.py` | L3：**全文唯一**读取 `is_admin` 的位置，只决定授权域 `scope ∈ {ALL, SELF, NONE}`，不决定 `ok` |
| 6 | `security/resource_policy.py` | L4 谓词层：`Resource`/`ResourceKind`/`KIND_TIER`/`ENTRY_ARCHIVED_TIER` + 10 个谓词；**零 `is_admin`**，只消费 `authority.scope` |
| 7 | `security/access_decision.py` | 唯一 L4 出口 `decide()`（L3→L2→L4，I1 合取）+ `Decision`/`DENY_STATUS`/`LAYER_STATUS`/`raise_for_decision()` |
| 8 | `oauth/__init__.py` | `oauth/` 子包导出面 |
| 9 | `oauth/store.py` | AS 持久层：`OAuthStore`（client/grant/token/consent-pending 四表，**无 SQL 外键**）+ `OAuthGrantAdapter` + `resolve_access_token()`（签名/exp/typ/aud/iss + 有状态查库） |
| 10 | `oauth/grants.py` | authlib grant 实现：强制 PKCE `S256`、授权码原子单次消费、Refresh Token Rotation + 重放吊销整链、RFC 7009 撤销端点 |
| 11 | `oauth/starlette_adapter.py` | authlib `rfc6749` 的 Starlette 请求/响应适配层（零外网请求） |
| 12 | `oauth/csrf.py` | consent 流程 CSRF：同源校验（`Origin`→回退 `Referer`→皆缺也拒）+ pending 行原子单次消费 |
| 13 | `oauth/wellknown.py` | `/.well-known/oauth-authorization-server`（RFC 8414）与 `/.well-known/oauth-protected-resource`（RFC 9728） |
| 14 | `oauth/server.py` | AS 对外路由：consent-context / consent 提交 / `/oauth/token` / `/oauth/revoke` / 用户 grant 列表与撤销 / admin client 管理（3 处 `Depends(require_admin)`）+ `mount_oauth()` |

**修改（14）**

| # | 文件 | 一句话职责 |
|---|---|---|
| 15 | `api/_shared.py` | 移除旧启发式 `_looks_like_jwt`，`_is_global_api_key_auth` 改判 `CredentialKind.MASTER_KEY`（调用签名不变） |
| 16 | `api/apikeys.py` | 4 端点 `require_auth` → `require_non_oauth_auth`（阻断 OAuth token）；承接可选 `scopes` 入参 |
| 17 | `api/auth.py` | `PATCH /me`、`DELETE /me`、`POST /change-password` 改 `require_non_oauth_auth`（`GET /me` 保持 `require_auth`） |
| 18 | `api/entries.py` | entry 路由全部判定收敛到 `decide()`；`?share=` 分支落实 R11（非成员 admin 对 team entry 404） |
| 19 | `api/files.py` | 6 处 `get_current_user` 收敛为 `resolve_principal`；复合 L4 条件块收敛为 `_resolve_entry_access()` |
| 20 | `auth.py` | `resolve_principal()` 收敛到 `classify()`；session JWT 增 `typ`/`aud`（旧 token 零迁移兼容）；`require_admin` 内置第一方凭证校验（**零 AS 代码**） |
| 21 | `config.py` | 新增 `PeekOAuth`（`PEEKVIEW_OAUTH__*`，默认 `enabled=False`） |
| 22 | `database.py` | `init_db(oauth_enabled=)` / `_run_migrations` 幂等建 AS 四表（无外键）+ `api_keys.scopes` 幂等 `ADD COLUMN` |
| 23 | `main.py` | OAuth 条件装配（`mount_oauth` 在 `_setup_static_files` 之前）+ 中间件放行 `.well-known`/`/oauth` + `FRONTEND_ROUTES` 补 `settings`/`oauth/authorize` + `.well-known` 干净 404 |
| 24 | `models.py` | `ApiKey.scopes` 可空列 + AS 四表（`user_id` 为普通整数列，不建外键） |
| 25 | `services/apikey_service.py` | `verify_api_key` 的 `expunge` 修正；`create_api_key(..., scopes=)`；撤销收敛到 `decide()` |
| 26 | `services/entry_service.py` | `can_read_entry`/`create_entry`/`get_entry`/`list_entries`/`update_entry`/`delete_entry` 全部收敛到 `decide()`；slug 保留字守卫**从 `FRONTEND_ROUTES` 派生**；`allow_local` 早退分支完整保留（Q15 硬边界） |
| 27 | `services/share_service.py` | `create_share`/`list_shares`/`revoke_shares` 三处散写收敛到 `decide()`；token/cookie 校验走 `GrantLifecycle` |
| 28 | `services/team_service.py` | 8 个 team 操作收敛到 `decide()`；`Team` 档位表不含 `admin_domain`（admin 对他人 team 仍 404） |

### 3.2 `peekview` 测试与依赖（9 个）

| # | 文件 | 动作 | 说明 |
|---|---|---|---|
| 29 | `backend/tests/test_datetime_naive_compat.py` | 改 | datetime 列计数基线 25 → 39（新增 4 张 AS 表贡献 14 列） |
| 30 | `backend/tests/test_entry_service.py` | 改 | 3 条 ownerless entry 更新显式传 `is_api_key_auth=True` |
| 31 | `backend/tests/test_fts_content.py` | 改 | 3 条同上（FTS 同步用例） |
| 32 | `backend/tests/test_share_team.py` | 改 | Q16 裁决：非成员 admin 建 team entry share `201` → `404` |
| 33 | `backend/tests/test_t082_dedup.py` | 改 | `_looks_like_jwt` 唯一性断言迁移为 `classify` 唯一性（0 + 1） |
| 34 | `backend/tests/test_tpv0107_access_decision.py` | 改 | P3 测试构造缺陷修正（`bdd_30` 首用户 admin 吸收 + 前置断言） |
| 35 | `backend/tests/test_tpv0107_credential.py` | 改 | P3 测试构造缺陷修正（`bdd_8` 清 cookie） |
| 36 | `backend/tests/test_tpv0107_oauth_as.py` | 改 | P3 测试构造缺陷修正（`bdd_23` 加唯一 `jti`；`bdd_24` 排除 FastAPI 内建 `/docs/oauth2-redirect`） |
| 37 | `backend/pyproject.toml` | 改 | `dependencies` 追加 `authlib>=1.3.0`（b7 提示的依赖同步） |

### 3.3 `mcp_server`（7 个 = 2 新 + 5 改）

| # | 文件 | 动作 | 一句话职责 |
|---|---|---|---|
| 38 | `packages/mcp-server/src/credential.ts` | 新 | 与后端同源的 `CREDENTIAL_PREFIXES`（`pv_`/`at_`）+ `classifyAuthorizationHeader`/`classifyCredential`，非法格式返回 `null` 不降级 |
| 39 | `packages/mcp-server/src/oauth-provider.ts` | 新 | 实现 MCP SDK `OAuthClientProvider` 的 `PeekViewOAuthClientProvider` |
| 40 | `packages/mcp-server/src/client.ts` | 改 | 接入下游 token exchange（`refresh_token` grant + rotation）；**不再透传客户端原始 `at_`** |
| 41 | `packages/mcp-server/src/config/file.ts` | 改 | `ConfigFileData` 增可选 `oauth` 配置段 |
| 42 | `packages/mcp-server/src/config/merge.ts` | 改 | 解析 `MCP_OAUTH_*`，`oauthEnabled` 默认显式 `false` |
| 43 | `packages/mcp-server/src/index.ts` | 改 | `serve` 命令向 `PeekViewClient` 传 OAuth 配置 |
| 44 | `packages/mcp-server/src/server.ts` | 改 | `authenticate` 接 `classifyAuthorizationHeader`；`oauthEnabled` 时注册 PRM 端点并在 401 带 `WWW-Authenticate`（仍仅 `StreamableHTTPServerTransport`，零 stdio） |

### 3.4 `frontend-v3`（6 个 = 3 新 + 3 改）

| # | 文件 | 动作 | 一句话职责 |
|---|---|---|---|
| 45 | `frontend-v3/src/api/oauth.ts` | 新 | `listGrants`/`revokeGrant`/`getConsentContext`/`submitConsent`（CSRF 走 `X-CSRF-Token` 头） |
| 46 | `frontend-v3/src/views/OAuthConsentView.vue` | 新 | 授权确认页；根元素 `data-consent-state` 锚定十态（含七态 B-3a） |
| 47 | `frontend-v3/src/components/settings/AuthorizedAppsTab.vue` | 新 | 「已授权应用」列表 + 悲观撤销（确认 → 禁用 → 成功后移除行） |
| 48 | `frontend-v3/src/components/ConfirmDialog.vue` | 改 | 容器加 `tabindex="-1"` + `@keydown.escape="cancel"`（props/emits 零改动） |
| 49 | `frontend-v3/src/router.ts` | 改 | `/oauth/authorize` 注册在 `/:slug` **之前** |
| 50 | `frontend-v3/src/views/SettingsView.vue` | 改 | `validTabs` 增 `authorized-apps`；桌面 tab + 移动 `section` 双套渲染 |

### 3.5 `docs` / `scripts`（2 个，均新增）

| # | 文件 | 一句话职责 |
|---|---|---|
| 51 | `docs/architecture/authz-model.md` | L1–L4 唯一验证入口表 + I1–I3 + 六实体×四问 + 凭证判别单源表 + **58 个 API × 6 个 MCP 工具** scope 推导全表 + BDD-12/BDD-15 边界声明 |
| 52 | `scripts/measure-revocation-latency.py` | 四类撤销延迟测量，输出「方法 / 实测值 / 环境」三字段（BDD-21）；硬拒 `~/.peekview/` 路径 |

### 3.6 新增文件归属说明（骨架 / CODE-MAP 机制不适用）

P4 卡片「新增文件核对表」仅当项目采用骨架（`P2-skeleton.md`）或 CODE-MAP（`agate-workspace/agents/CODE-MAP.md`）
机制时填写。本任务**两者均不存在**（实测 `ls` 两者皆 `No such file`）⇒ 本节不适用，P4 gate 的对应判据为
WARNING-only 且不触发。

---

## 4. `[DESIGN_GAP]` 汇总（8 条，逐条含处置）

计数口径：`grep -cE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-b*.md` = **8**。分布：`b8` 4 条、`b10` 3 条、`b13` 1 条；
`b1`–`b7`、`b9`、`b11`、`b12`、`b12b` 零条。

> **与派发指引的差异（如实登记）**：`P4-dispatch-context-implementer-summary.md` 第 4 项只列了 4 条
> （`b10` ×3 + `b13` ×1），**漏计 `b8` 的 4 条**。本文按 `P4-progress-b*.md` 实际计数收录全部 8 条；
> P7 的 `design_gap_count` 应按 **8** 配对，否则 `check-gate.py P7` 的
> `design_gap_count == design_gap_reviewed_count` 判据会因少算 4 条而配对失配。

### 4.1 `b10-main-wiring`（3 条 —— 主 Agent 已在 `orchestrator-log.md:218-219` 明示"确认采纳"）

[DESIGN_GAP: `main.py` 全局 master key 中间件的 `len(token.split(".")) != 3 and token == api_key` 是**恒假死代码**（注释写"3 段 JWT 就放行"，条件却要求"不是 3 段"），使"已设 master key 时携带合法会话 JWT 的一切请求被 401"；实现改为 `== 3 or token == api_key`，非 JWT 形态的 master key 行为不变]

- **处置**：`[DESIGN_GAP_REVIEWED: 已确认——主 Agent 采纳（orchestrator-log.md:218）]`
- **验证**：`grep -n "len(token.split" backend/peekview/main.py` → `380: if len(token.split(".")) == 3 or token == api_key:`（实测）
- **性质**：既有缺陷修复，落在 BDD-38 兼容面内，非设计偏离。

[DESIGN_GAP: `init_db(oauth_enabled=)` 在 `create_app` 与 `lifespan` **两处**都传；派发指引只点名前者，但 `lifespan` 是真实启动路径的同名调用，只改一处会使测试路径与生产启动路径行为分裂]

- **处置**：`[DESIGN_GAP_REVIEWED: 已确认——主 Agent 采纳（orchestrator-log.md:219）]`
- **验证**：`grep -n "oauth_enabled" backend/peekview/main.py` → `94:`（lifespan）与 `206:`（create_app）两处（实测）。

[DESIGN_GAP: `.well-known` 的干净 404 落在 `serve_spa_catchall` 内而非独立路由；P2 §4 只要求"未知子路径不产生 Entry not found"，放在 catch-all 内可覆盖任意未知子路径且不新增路由条目、不影响 BDD-19 的 index 断言]

- **处置**：`[DESIGN_GAP_REVIEWED: 已确认——主 Agent 采纳（orchestrator-log.md:219）]`
- **验证**：`backend/peekview/main.py:635` 有 `if path == ".well-known" or path.startswith(".well-known/")`；隔离实例实测
  `GET /.well-known/does-not-exist` → `404 {"detail":"Not found"}`（**不含** "Entry not found"）。

### 4.2 `b8-oauth-surface`（4 条 —— 主 Agent 日志未点名，**待审查**）

[DESIGN_GAP: P2 未规定 consent 端点的请求体编码，实现同时接受 `application/json` 与 form-encoded（单测用 JSON、E2E 用表单，两种都必须过），未引入 Content-Type 分支上的行为差异]

- **处置**：`待 P7 配对审查`。依据：两种编码的实际消费方由不同测试层决定（`test_tpv0107_csrf.py` 用 JSON、
  `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 用表单），不引入分支差异是合理的最小实现。

[DESIGN_GAP: P2 未规定 consent-context 的非法 client / 越权 scope 的具体状态码，实现取 `400`（对齐前端 spec 的 `error.code` 契约 `invalid_client` / `scope_forbidden`），未使用 `404`]

- **处置**：`待 P7 配对审查`。注：该 `400` 选择使"不存在的 client"与"存在但越权"在状态码上不可区分，
  但错误体 `error.code` 仍可区分（`invalid_client` vs `scope_forbidden`），不构成枚举 oracle 的实质放宽
  （两者都要求已认证用户，且不泄露 client 是否存在之外的属性）。

[DESIGN_GAP: `mount_oauth` 用 `add_api_route` 逐条扁平注册 `.well-known` 路由而非 `include_router`——FastAPI 0.138.0 的 `include_router` 把路由包进 `_IncludedRouter` 嵌套节点，导致 BDD-19 的扁平 `app.routes` 路径断言看不到 `/.well-known/*`]

- **处置**：`待 P7 配对审查`。**本汇总亲测复核成立**：OAuth 启用实例的 `app.routes` 中
  `/.well-known/*` 出现在 index 18/19（扁平 `APIRoute`），而 10 个 `include_router` 挂载的模块呈现为
  index 4–13、20 的 `_IncludedRouter` 节点——即 BDD-19 的扁平路径断言确实只能看到 `add_api_route` 注册的路由。

[DESIGN_GAP: P2 未规定 `POST /api/v1/admin/oauth/clients` 的失败状态码，实现取 `400`（`ValidationError`），落在 BDD-44 断言允许的 `{400,403,422}` 内]

- **处置**：`待 P7 配对审查`。取 `400` 在测试允许集合内，且与项目既有 `InvalidSlugError`(400) 风格一致。

### 4.3 `b13-frontend-settings`（1 条 —— 日志已登记，措辞为 NOTE 而非"采纳"）

[DESIGN_GAP: P2 未指定 `activeTab` 在 `route.query` 不响应式更新时的行为；实现把 `activeTab` 由纯 computed 改为 `tabOverride` ref + `watch(route.query.tab)` 重置的双向 computed，以确保 tab 点击后内容区立即切换]

- **处置**：`待 P7 配对审查`（`orchestrator-log.md:220` 已登记为 NOTE）。
- **回归证据**（批内实测，非本文复跑）：`t068-account-settings.spec.ts` 19/19 PASS、
  `t080-admin-route-guard.test.ts` 7 passed / 3 skipped ⇒ 未破坏既有 tab 语义（含 `?tab=` 回退与前进后退）。

---

## 5. 既有测试同步更新清单（须在 P7 记 `[DEVIATION]`）

契约驱动优先：以下 6 处是**设计要求与既有测试/夹具冲突时按设计要求更新既有测试**的结果（RM-AG0107 / DEBT0054），
不是"改测试迁就实现"。**P3 红绿灯测试的语义未被削弱**（见 §5.2 与 §5.3 的区分）。

### 5.1 既有测试的契约更新（5 项）

| # | 文件 | 更新内容 | 依据 |
|---|---|---|---|
| 1 | `backend/tests/test_share_team.py` | `test_bdd_11_owner_and_admin_create_share_for_team_entry`：非成员 admin 建 team entry share 期望 `201` → **`404`** | Q16 裁决 + BDD-32（`admin_domain` 要求 `resource.team_id is None`） |
| 2 | `backend/tests/test_t082_dedup.py` | `test_bdd_11_looks_like_jwt_unique`：由"`_looks_like_jwt` 定义数 = 1"迁移为"`_looks_like_jwt` 定义数 = 0 **且** `classify` 定义数 = 1 且落在 `security/credential.py`" | P2 `§1.1:184`（判别入口迁移）+ BDD-33 |
| 3 | `backend/tests/test_entry_service.py`（3 条 `TestUpdateEntry`）+ `backend/tests/test_fts_content.py`（3 条 `TestBDD4FTSSyncAfterFileChanges`） | 直接调用 `update_entry(slug, ...)` 更新**无主 entry**（`owner_id=None`）的用例补 `is_api_key_auth=True` | 旧代码因 `None != None` 为 False 而误放行；收敛到 `decide()` 后 `owner` 谓词要求 `authority.user_id is not None`。这 6 条是 **service 层/CLI-local 语义**用例，补凭证即恢复原意 |
| 4 | `backend/tests/test_datetime_naive_compat.py` | `test_bdd_16` datetime 列计数基线 `25` → `25 + 14 = 39` | 新增 4 张 AS 表带来 14 个 datetime 列；实测新增 14 列**全部显式 `timezone=False`**（`implicit == []`），故为计数基线过期而非缺陷。保留精确等值断言，使未来新表仍能在此处响亮失败 |
| 5 | `backend/tests/test_tpv0107_*.py`（4 处 P3 测试构造缺陷修正） | ① `test_bdd_30`：先注册 `i1seed` 吸收"首个用户自动升 admin"再注册 `i1alice`，并加前置断言 ② `test_bdd_8`：`_register_user` 后补 `ac.cookies.clear()` ③ `test_bdd_23`：`_mint` 加唯一 `jti`（否则 `""`/`None` scope 生成字节相同 JWT → `token_hash` UNIQUE 冲突）④ `test_bdd_24_26_27`：排除 FastAPI 内建 `/docs/oauth2-redirect` | 实测取证：① `api/auth.py::is_first_user` 使首个注册用户 `is_admin=True`；② `r_anon` 实带 owner cookie 返回 200；③ `sqlite3.IntegrityError: UNIQUE constraint failed: oauth_tokens.token_hash`；④ 任何 FastAPI app 都含该内建路由（`FastAPI().routes` 实测） |

### 5.2 与"不许改 P3 测试迁就实现"的边界（本任务守住了）

- 上表第 5 项是**测试自身构造缺陷**（夹具/断言口径错，与被测行为无关），非"实现不达标就改断言"：
  - `bdd_30` 的 `decide()` 本身经直测**完全正确**（alice(1) 写 bob(2) 私有 → `False/L4`），修的是夹具把
    "普通用户 A"错配成 admin；
  - `bdd_8` 修的是 cookie 残留导致的"假匿名"；
  - `bdd_23` 修的是 mint helper 制造测试内数据冲突；
  - `bdd_24` 修的是断言把框架内建路由误当本任务路由。
- 上表第 1–4 项是**仓库既有（非 P3 新增）测试**因设计要求而必须更新——P3 新增的 `test_tpv0107_*` 的
  BDD 断言语义（状态码、放行/拒绝方向）一处未削弱。

### 5.3 未采纳的扩边（如实登记，不静默做）

- `ConfirmDialog.vue` 的 `:focus-visible` token 校正**未做**：实测该文件原本**无任何 `:focus-visible` 规则**
  （`grep` 零命中），无校正对象；新增该规则属扩边（P2 明确"不得顺手实现焦点陷阱"）⇒ 按最小实现原则不新增。
- `api/shares.py` **未改**（不在 b5 输出面）：`share_service.create_share/list_shares/revoke_shares` 保持原签名并
  新增可选 `credential: Credential | None = None`，未传时用 `_fallback_credential()` 构造 `SESSION_JWT` 兼容凭证
  ⇒ `api/shares.py` 与 `test_share_team.py:59` 的既有直调零改动即可继续工作。

---

## 5.4 ✅ [CORRECTION 2026-11-30] 汇总期发现的实现缺口：`teams` / `shares` / `stars` 路由未透传 `Credential`

> **[CORRECTION 2026-11-30，主 Agent]**：本节记录的缺口**已在 P4 期间修复**（`p4-l2fix`，同一 P4 commit 内），
> 并有 `backend/tests/test_tpv0107_l2_bypass.py` 4 个用例守护。修复后实测：`api/teams.py` 9 处、
> `api/shares.py` 4 处、`api/stars.py` 3 处 credential 引用；空 scope OAuth token 对
> teams PATCH/DELETE、shares POST、stars GET **全部 403**；仅 `read` scope 时写操作 403 而 `GET /stars` 200。
> **本节以下内容保留为「当时的发现记录」，不是当前状态。**

> **性质**：这不是 `[DESIGN_GAP]`（不是"P2 有歧义我自主决策"），而是**实现与该批自己声明的 `decide()` 收敛目标不一致**——
> `b6` 的交付能力写的是"team 域 + apikey 域判定走 `decide()`"，实际 `api/teams.py` 从未把
> `request.state.credential` 传进 `team_service`，于是 `team_service` 内的 `decide()` 判的是**伪造的
> `SESSION_JWT` 全权凭证**而非真实请求凭证。因协议标签里最贴近的是 `[SCOPE+]`（发现 P1/P2 未覆盖、但必须做的事）
> 与 `[DESIGN_GAP]`（自主决策），**两者都不准确**，故此处单列成节并明确标注，供主 Agent 决定按哪种流程回补。

### 5.4.1 复现与证据（隔离实例实跑，非推演）

用 P3 测试自带的 `_create_isolated_app(oauth_enabled=True)` + `_issue_oauth_token()` 构造**非 admin** 用户与
**空 scope / 仅 read scope** 的 OAuth token，实测：

| 端点 | `authz-model.md` 声明所需 scope | 空 scope token | 仅 `read` scope token | 结论 |
|---|---|---|---|---|
| `GET /api/v1/stars`（#9） | `read` | **200** | 200 | 空 scope 放行 ⇒ **违反 I2** |
| `GET /api/v1/teams`（#10） | `read` | **200** | 200 | 同上 |
| `GET /api/v1/teams/{slug}`（#11） | `read` | **200** | 200 | 同上 |
| `PATCH /api/v1/teams/{slug}`（#18） | `write` | **200** | **200** | 只读 token 可改团队 ⇒ **I1 越权** |
| `DELETE /api/v1/teams/{slug}`（#26） | `delete` | **204** | **204** | 只读 token 可**删团队** ⇒ **I1 越权** |
| `GET /api/v1/entries/{slug}/shares`（#22） | `share` | **200** | **200** | 空 scope 可读分享配置 |
| `POST /api/v1/entries/{slug}/shares`（#23） | `share` | **201** | **201** | 空/只读 token 可**签发分享链接** |
| `GET /api/v1/entries`（#1） | `read` | 403 | 200 | ✅ 正确（对照组，证明探针本身有效） |

对照组的 `GET /api/v1/entries` 在空 scope 下正确返回 403、在 `read` 下返回 200 —— 证明**探针构造正确**，
上表的 200/204/201 不是探针缺陷。

### 5.4.2 根因（源码直读 + 行号）

1. `backend/peekview/api/teams.py`：全文件 `credential` 引用数 = **0**。8 个路由（`POST ""`/`GET ""`/
   `GET /{slug}`/`PATCH /{slug}`/`DELETE /{slug}`/`POST /{slug}/members`/`DELETE /{slug}/members/{user_id}`/
   `POST /{slug}/leave`）全部写 `Depends(require_auth)` 后**只传 `current_user.id`**，从不传 `request.state.credential`。
2. `backend/peekview/services/team_service.py:159-163`：`credential or _fallback_credential(session, current_user_id)`
   —— 因路由未传，恒走 fallback。
3. `backend/peekview/services/team_service.py:66-71` 的 `_fallback_credential()` 返回
   `Credential(kind=CredentialKind.SESSION_JWT, ..., scopes=SESSION_FULL_SCOPES)`；
   而 `security/credential_limit.py:55-56` 对 `SESSION_JWT` 直接 `return ALL_SCOPES`
   ⇒ **L2 恒放行**。`decide()` 因此只剩 L3（用户是否激活）+ L4（资源归属）两道，**L2 形同不存在**。
4. 同一形态存在于 `services/share_service.py`（3 处 `credential or _fallback_credential(...)`，
   `api/shares.py` 的 `credential` 引用数 = **0**）与 `services/star_service.py`（**零** `decide`/`credential`，
   `api/stars.py` 的 `credential` 引用数 = **0**，`list_starred` 根本没有任何 `decide()` 调用）。

`api/entries.py`（`credential` 引用 9 处，经 `_user_or_master_credential()` 透传）与 `api/apikeys.py`
（3 处，且改用 `require_non_oauth_auth`）是**做对了的对照组** —— 证明正确做法在代码库中已有既有范式。

### 5.4.3 为什么既有测试没抓到

- `test_bdd_31_normalize_scopes_9_state_matrix`（P2 `§6 #10`）**只测归一函数本身**（`normalize_scopes`
  的 9 种输入输出），不经过 HTTP 链路，因此测不到"路由层丢凭证"。
- `test_z1` 的 19 个禁授端点全部走 `require_non_oauth_auth`（L2 在**依赖层**就拒绝，不依赖 service 透传），
  故 `teams`/`shares`/`stars` 的 L2 缺口不在它的覆盖面内。
- `test_bdd_2` 的 48 格矩阵用的是 `SESSION_JWT`/匿名/`pv_`，**不含 OAuth token 的 scope 维度**。
- 全量 1278 passed 属实——**这是测试覆盖缺口，不是测试失败**。

### 5.4.4 影响判定

- **I2（缺省拒绝）**：`authz-model.md` §1.1 明写"`normalize_scopes` 返回 `None` 或空集时，
  `credential_limit()` 除 `account` 类自管操作外一律拒绝"。实测空 scope token 对上述 7 个端点放行 ⇒ **I2 实际未生效于这些端点**。
- **I1（Scope 不能提权）**：`read`-only token 可 `PATCH`/`DELETE` 团队、可签发 share ⇒ **L2 未收敛凭证能力**。
- **P2 `§6 #1` 的判据不受影响**（`decide()` 仍是唯一出口，散写 grep 仍为 0），但 **`decide()` 的入参是错的**，
  故"唯一出口"这一形式判据通过、而"L2∧L3∧L4 合取"这一**语义**判据在 team/share/star 域**未成立**。
- **P5/P6 风险**：P2 的 `gate_commands.P5` 与全量 pytest **都会通过**（测试无此覆盖）⇒ 该缺口不会被现有门禁拦下。

### 5.4.5 建议处置（供主 Agent 裁决，本次不实施）

1. 按 `api/entries.py::_user_or_master_credential()` 的既有范式，为 `api/teams.py`（8 路由）、
   `api/shares.py`（3 路由）、`api/stars.py`（2 路由）透传 `request.state.credential`；
   `star_service.list_starred` / `unstar_batch` 需要新增 `credential` 形参并接入 `decide()`。
2. 保留 `_fallback_credential()` 仅用于 `cli.py` 与既有单测的直调路径，**不可**作为 HTTP 路由的缺省。
3. 补 P3 红灯：对 `teams`/`shares`/`stars` 各加一条"空 scope OAuth token → 403"+"`read` token 写操作 → 403"，
   使该缺口今后可被全量 pytest 拦下。
4. 回补后需重跑 `verify_spec_derived.py`（它只校验文档↔SPEC↔OpenAPI，**不会**发现路由丢凭证，故不能作为本项验证）。

> **提交前必读**：本项是**安全语义**级别的缺口（只读 token 可删团队），建议主 Agent 在 P4 gate 前决定是否回退
> 到 `b6`/`b5` 定向修复，而不是记入 DEBT 后放行。

---

## 6. P2 `§6` 完成标志对照表（#1–#20 逐条）

口径：`已达成（机械实测）` = 本次亲自跑命令/探针取得证据；`由 P5 验证` / `由 P6 验收` = 该判据本质属全量或
人机验收面，P4 不越厨代庖。

| # | 判据 | 状态 | 证据 / 落点 |
|---|---|---|---|
| 1 | `decide()` 是 L4 唯一出口；散写检查 0 命中 | **已达成（机械实测）** | `grep -rn "is_public or is_admin\|not entry.is_public and not is_admin" backend/peekview/` = **0** |
| 2 | `classify()` 是判别唯一出口；`_looks_like_jwt` 0 命中 | **已达成（机械实测）** | `grep -rn "_looks_like_jwt" backend/peekview/` = **0**；`grep -c "def classify(" security/credential.py` = **1** |
| 3 | `auth.py` 内无 AS 代码 | **已达成（机械实测）** | `grep -rniE "oauth\|grant\|authorization_server" backend/peekview/auth.py` = **0** |
| 4 | OAuth 关闭时 `app.routes` 无 `oauth`/`.well-known` | **已达成（机械实测）** | 隔离实例 `create_app()`（默认 `oauth.enabled=False`）→ 过滤后 `oauth routes off: []` |
| 5 | `.well-known/*` 三 Accept × 两配置均 `200 application/json` | **已达成（机械实测）** | 12/12 全绿：`*/*`、`application/json`、`text/html` × 两端点 × {未设, 已设 `PEEKVIEW_SERVER__API_KEY`} |
| 6 | `test_tpv0107_access_decision.py` 覆盖 Q16 6 行 + I1/I2/I3 正反例 | **已达成（由 P5 全量确认）** | 该文件 9 个用例含 `test_z3_n10_r11`（Q16 表）、`test_bdd_30`（I1）、`test_bdd_32`（I3） |
| 7 | `docs/architecture/authz-model.md` 含 58 行 + 6 工具全表 | **已达成（机械实测）** | 表格带序号行计数 = **58**；MCP 工具表 6 行 + 表头（§4.3） |
| 8 | E2E spec 在 Desktop + Mobile 两 project 全绿，testid 用作用域前缀 | **由 P6 验收** | spec 672 行 16 tests 已就位；`make debug-test` 未在 P4 执行 |
| 9 | `measure-revocation-latency.py` 输出四类撤销三字段 | **已达成（机械实测）** | 亲跑 `--json`：5 条结果（`api_key_revoke` / `share_revoke` / `oauth_grant_revoke` / `oauth_client_disable` / `user_disable`），每条含 `method` + `latency_ms` + `environment` |
| 10 | `scopes` 归一表有表驱动测试（9 种输入） | **已达成（机械实测）** | `test_bdd_31_normalize_scopes_9_state_matrix` 存在且在全量中通过 |
| 11 | `user_permission` 全文只有一个定义 | **已达成（机械实测）** | `grep -rn "def user_permission" backend/peekview/` = **1**（`security/user_permission.py`）；设计文档锚定行计数 = 1 |
| 12 | L4 内不出现 `is_admin` | **已达成（机械实测）** | `grep -c "is_admin" security/resource_policy.py` = **0** |
| 12b | L4 action 分档五条红灯（①非owner写公开entry拒 ②team成员写/删team entry拒 ③team成员+团队owner read/download放行 ④team成员 POST /shares 拒 ⑤团队owner读team entry放行） | **已达成（由 P5 全量确认）** | `test_bdd_3_user_permission_team_owner_and_archived_five_subjects` 覆盖 ③④⑤ 方向（read/download 200、write/delete/share 404） |
| 12c | 五类 `resource.kind` 均可判定；admin 对他人 team 5 项 404；admin 撤销他人 ApiKey 200 / 非 owner 403；admin 往他人 team 建 entry 422；`resource=None` 只在 4 个列表/批量端点 | **已达成（机械实测 + 由 P5 确认）** | `decide(..., None)` 实测调用点 = `entry_service.py:628`、`team_service.py:161`、`files.py:177`、`share_service.py:87/174/223`；admin 5×404 与 ApiKey 403 由 `test_z3`/`test_z1` 覆盖。**注**：`resource=None` 的声称面已扩到 `GET /stars` 与 `GET /teams`，而这两条路由的 `decide()` 实际收到的是 `_fallback_credential` 伪造的全权凭证 —— 见 **§5.4** |
| 12d | `USER_ACTIONS` / `ACTION_TO_SCOPE` 各 ≤1 定义；`security/` 下 `'expired'` 字面量 = 0 | **已达成（机械实测）** | 常量分别单点定义于 `user_permission.py:11`（**从 `ACTION_TO_SCOPE` 派生，非手抄**）与 `credential_limit.py:16`；`security/` 下 `'expired'`/`"expired"` 字面量 = **0**（仅 `is_expired()` 方法名，非 EntryStatus 成员） |
| 13 | AS 路由在 catch-all 之前；`/oauth/authorize` 走 SPA | **已达成（机械实测）** | OAuth 启用实例：`/.well-known/*` index **18/19** < `serve_spa_catchall` index **23**；`GET /oauth/authorize`（`Accept: application/json`）→ `200 text/html` 且含 `id="app"` |
| 14 | `FRONTEND_ROUTES` 含 `settings`/`oauth/authorize`；两路由双 Accept 均 200 HTML 且无 "Entry not found" | **已达成（机械实测）** | `FRONTEND_ROUTES = {'', 'explore', 'login', 'oauth/authorize', 'settings', 'settings/apikeys'}`；`/settings` 与 `/oauth/authorize` 在 `Accept: application/json` 下均 `200 text/html` 含 `app` |
| 15 | 确认页七态可观测 + `ConfirmDialog` Escape 关闭 | **由 P6 验收** | spec 断言 7 个 `data-consent-state` 取值；`ConfirmDialog.escape.spec.ts` 3 用例已就位；E2E 未在 P4 执行 |
| 16 | BDD-44 可执行（`make debug-seed` 后 `oauth_clients` 含 `client_id='mcp'`；按部署文档授权后 grant +1、设置页非空态） | **已补齐（前置条件具备，端到端由 P6 实跑）** | `scripts/seed-debug.py` 新增 `seed_oauth_client()`（幂等 `POST /admin/oauth/clients` 预置 `client_id='mcp'`）；`docs/process/oauth-deployment.md` 已建（含 §3.2 授权链步骤）。**[CORRECTION 2026-11-29]** 原判「未达成」是撰写时实况，主 Agent 随后已补齐 —— 见 §2.1 |
| 17 | client 管理端点 3×`require_admin` + 非 admin 三端点 403 + 58 ops 不增 + POST 幂等 201/200 | **已达成（机械实测 + 由 P5 确认）** | `grep -c "Depends(require_admin)" oauth/server.py` = **3**；OAuth 关闭实例 `sum(len(m) for m in app.openapi()["paths"].values())` = **58**；幂等由 `test_bdd_44_admin_oauth_clients_idempotency_and_public_client_config` 覆盖 |
| 18 | slug 保留字守卫为派生式 + 逐路由按 `FRONTEND_ROUTES` 派生 + 不误伤自动 slug | **已达成（机械实测）** | `services/entry_service.py:342`：`reserved_slugs = frozenset(main_mod.FRONTEND_ROUTES) \| {"api","users","health"}`（实时导入派生，支持 `monkeypatch` 生效）；`test_c4_c5_create_entry_reserved_slug_guard_derived_from_frontend_routes` 通过 |
| 19 | 设计形式化与验收脚本同源：`verify_spec_derived.py` 12 项 CHECK 全 PASS | **已达成（机械实测）** | 亲跑 → `RESULT: 12/12 checks PASS`（含 CHECK-10 `openapi=58 ops` 对账、CHECK-11 Container 6/6 场景） |
| 20 | Z1 全集阻断 + Z2/Z4 `Container` 三层状态码与四分支 + N10 Team 成员可读 | **已达成（由 P5 全量确认）** | `test_z1`（19 个禁授端点全 403 + 反向对照 200/403）、`test_z2_z4`（401/403/422/201 四分支）、`test_z3`（N10 成员 200）全通过 |

**小计（按上表逐行数，不另做算术）**：已达成 **20** 项 · 由 P5/P6 承担 **2** 项（#8、#15）·
#16 原判未达成，**[CORRECTION] 已由主 Agent 补齐**（见 §2.1）·
**形式上达成但语义存缺口 1 项（#12c 的 `resource=None` 声称面，见 §5.4）**。

---

## 7. `[SCOPE+]` / `[SCOPE_GAP]` / `[CLARIFY]`

- **`[SCOPE+]`：无**。15 批的 `P4-progress-b*.md` 全部声明零 `[SCOPE+]`（实测
  `grep -l "\[SCOPE+\]" P4-progress-b*.md` 无命中，仅 `b13` 提及"无 `[SCOPE+]`"）。
- **`[SCOPE_GAP]`：无**。各批 dispatch-context 的 `output` 与 P2 `§8` 批次表逐批一致（`b6` 的
  `api/apikeys.py`、`b10` 的 `api/auth.py`、`b13` 的 `ConfirmDialog.vue` 均已在 `dispatch_plan` 的
  `output` 中列出，非事后追加）。
- **`[CLARIFY]`：无**。各批对 P2 的疑问全部以 `[DESIGN_GAP]` + 自主决策的形式落地（§4），无"暂停等 architect 解答"的阻塞点。
- **`[CAPABILITY_GAP]`：无**。`authlib` 在隔离 venv 安装成功（`1.9.10`）并同步进 `pyproject.toml`；
  全部测试在 `tmp_path`/`tempfile` 隔离实例内可跑，无缺依赖/端口占用阻塞。

---

## 8. 三端测试基线（主 Agent 实测数据 + 本次复核）

由主 Agent 于 P4 收口时亲跑；本次汇总为**独立复核**（非转述）：对可复跑项重新执行并核对数值一致。

| 项 | 命令 | 主 Agent 记录 | 本次复核 | 结论 |
|---|---|---|---|---|
| 后端全量 | `cd backend && .venv/bin/python -m pytest tests/ -q` | **0 failed**（EXIT=0，含 8 个 `test_tpv0107_*.py`） | **1278 passed, 3 skipped** in 124.20s，`exit 0` | ✅ 一致（0 failed） |
| 前端全量 | `make test-frontend` | **1550 passed / 4 skipped**（131 files） | **131 files passed / 1550 passed \| 4 skipped (1554)**，`exit 0` | ✅ 一致 |
| MCP 单元（`gate_commands.P5_mcp` 口径） | `make test-mcp-unit`（= `npm run test:unit`） | **278 passed**（18 files） | **18 files passed / 278 passed (278)**，`exit 0` | ✅ 一致 |
| MCP 本任务新增 spec | `npx vitest run tests/tpv0107_oauth.test.ts` | — | **1 file / 16 passed**，`exit 0` | ✅ 新 spec 独立全绿 |
| 架构适应度 + L2 协议 | `pytest tests/test_tpv0107_fitness.py tests/test_tpv0107_grant_protocol.py -q` | — | **12 passed**，`exit 0` | ✅ |
| P2 形式化对账 | `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_spec_derived.py` | （P2 `§6 #19` 要求 P5 复跑） | **12/12 checks PASS** | ✅ |
| Lint | `make lint` | exit 0 | `All checks passed!`，**exit 0** | ✅ 一致 |
| Typecheck | `make typecheck` | exit 0 | `✓ type check passed`，**exit 0** | ✅ 一致 |

### 8.1 批级证据缺口（`P4-evidence/` 覆盖 9/15）

存在日志：`b1`(exit 1，`expected_red` 已声明) · `b2`(0) · `b3`(exit 1，等待下游) · `b4`(0) · `b5`(0) · `b6`(0) ·
`b9`(0) · `b11`(0) · `b12b`(0)。
**无日志**：`b7`、`b8`、`b10`、`b12`、`b13`、`b14`。

补充说明（不改变上表判定）：
- `b1` 与 `b3` 的 `exit_code: 1` 是**批级时点**的预期状态（`expected_red` 已逐条声明指向未完成的下游批次），
  不代表实现缺陷；两者对应的用例在全量基线中已通过。
- ⚠️ **`b5`/`b6` 的 `exit_code: 0` 不能作为"该批交付能力已达成"的证据**：§5.4 证明这两批的
  `tests_filter` 集合（`test_file_service/test_entry_file_order/test_raw_api/test_share_access/test_share_security`
  与 `test_team_visibility/test_apikey/test_admin_perm`）**均不含"OAuth token 空/窄 scope 访问 teams·shares·stars"** 的用例，
  故绿灯与"L2 生效"无关。这是**测试覆盖缺口**，不是测试失败——门禁层无法拦下，需靠 §5.4 的人工发现。
- 无日志的 6 批，其验证依据由 §8 全量基线承担（`b7`/`b8`/`b10` 的产物集中在后端 8 个 `test_tpv0107_*.py`，
  全量 1278 passed 已覆盖；`b12`/`b13` 由前端 1550 passed 覆盖；`b14` 的 E2E 归 P5/P6）。
- `P4-evidence` 的 `git_head` 字段统一为 `9c59ad16634a74d218c3e668959c2fe0a6911fd1`（P3 commit），
  即各批日志是相对同一基线记录的，未随批次推进更新——这是批级证据的既有形态，非异常。

---

## 9. 口径声明与差异登记

1. **改动面以 git 为准**：本文 §3 的文件清单取自 `git diff HEAD --numstat`（暂存区 + 工作区）与
   `git ls-files --others --exclude-standard` 的并集，排除 `agate-workspace/`。合计 **52 文件 / +7289 / −525**。
   `git diff --cached --shortstat` 单独为 `46 files changed, +7243 / −511`，`git diff --shortstat`（未暂存）为
   `8 files changed, +100 / −15`——两者之和去重后即上述 52 文件口径。
2. **`backend/tests/test_tpv0107_oauth_as.py` 处于 `MM` 状态**（部分暂存 + 部分未暂存改动），内容为同一处
   P3 测试构造缺陷修正的前后两段（`jti` 与 `/docs/oauth2-redirect` 排除）；本文按最终工作区内容描述。
3. **`[DESIGN_GAP]` 计数差异**：派发指引列 4 条，实际 8 条（`b8` 的 4 条被漏计）——已在 §4 开头显式登记，
   P7 配对须按 8 条。
4. **`b14` 两项产出缺失**：已在 §2.1 单独成节登记（含可判定的影响与证据链），未在批次表中计入"已完成"。
5. **未运行的部分**：`gate_commands.P5_e2e`（`E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test`）在 P4
   未执行——它需要 `make debug-start` 起的存活服务，属 P5 gate / P6 验收面。本文不对其结论作任何断言。
6. **本文不含任何代码改动**：仅创建本文件（`P4-implementation.md`），未修改任何源码、测试、脚本或配置，
   未做任何 git 写操作（仅 `git status` / `git diff` / `git ls-files` 只读查询）。
7. **§5.4 的实现缺口是"发现"而非"缺陷登记"**：它不属于 `[DESIGN_GAP]` 语义（不是 P2 歧义下的自主决策），
   故**未**计入 8 条 `DESIGN_GAP` 计数——这与 `grep -c "^\[DESIGN_GAP:"` = 8 一致。若主 Agent 认为应
   按 `[SCOPE+]` 走 P1 基线增补，则 §5.4 可作为该增补的证据来源；若按 P4 重试处理，则需回退 `b5`/`b6` 的
   `api/{teams,shares,stars}.py` 范围。

---

## 10. 返回主 Agent 的三行摘要

1. **产出**：`agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/P4-implementation.md`——汇总 15 批实现、52 文件改动面、8 条 `DESIGN_GAP` 与 6 处既有测试同步更新，含 P2 `§6` #1–#20 逐条对照；**并额外发现 1 处门禁抓不到的安全语义缺口（§5.4）**。
2. **数据**：15 批（14 批代码已落地 + `b14` 仅 E2E spec 到位、`oauth-deployment.md` 与 `seed-debug.py` 的 OAuth 段缺失 ⇒ 当时 `§6 #16` 未达成；**[CORRECTION]** 二者随后已由主 Agent 补齐，`§6 #16` 现为已达成） / **67 文件**（`git diff --numstat a4e02aa8^..a4e02aa8 -- . ':!agate-workspace'` = 67；聚合时先记的是 52，之后同 commit 内又并入 `p4-l2fix`/`p4-csofix`/`p4-mcpfix` 与主 Agent 自补 `b14` 的产物） / `[DESIGN_GAP]` **8** 条（派发指引漏计 `b8` 的 4 条） / **`[SCOPE+]-类缺口 1 项（已修复）**：`teams`·`shares`·`stars` 路由当时未透传 `Credential`，空 scope OAuth token 可 `PATCH`/`DELETE` 团队、可签发 share（§5.4，全量 1278 passed 无法拦下）；**[CORRECTION] 已由 `p4-l2fix` 修复并加 `test_tpv0107_l2_bypass.py` 守护**。
3. **自检**：`check-frontmatter.py P4-implementation.md` → **exit 0**；`implementation_dir: backend/peekview/` 存在；`grep -c "^\[DESIGN_GAP:"` = **8** = 汇总条目数。
