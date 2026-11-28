---
phase: P1
task_id: TPV0107
type: progress
parent: P0-brief.md
trace_id: TPV0107-P1-progress-20261129
status: done
created: 2026-11-29
agent: analyst
---

# P1 progress — TPV0107（analyst）

## 2026-11-29 起步
- 已读 `P1-dispatch-context-analyst.md`（435 行，含派发指引 12 条约束 + objective_info 实测事实 + 6 条未验证断言）
- 已读 `~/.agate/v0.83.4/agate/assets/execution-roles/analyst.md`（角色定义，270 行）
- 已读 `P0-brief.md` 全文（641 行）：C1–C32 / W1–W6 / D1/D4/8.3 已定 / D2–D3、D5–D12 待 S1 / R1–R8 / U1–U14
- 下一步：读 `agate-workspace/agents/project.md`（gate 命令、测试基线），再做 P0 时效性质疑 + S0 复核

## S0 复核 step 1：静态 grep（已完成）
- `scope` 在 auth.py / _shared.py = **0 / 0**（A7 成立）。全仓 `scope` 命中 13 处，全部是 **slowapi 限流器参数**（`@limiter.shared_limit(..., scope="entries_write")`，stars.py×2 + entries.py×5）与**注释里的英文单词**（entry_service/team_service/star_service 共 6 处）——与授权 scope 无关。**新增：slowapi 的 `scope=` 与 OAuth scope 同名易混，属命名雷区（P1 记录，非缺陷）**
- `oauth` 三处 src（backend/frontend-v3/src/mcp-server/src）全量 = **0 命中**（A6/A7 佐证）
- `require_admin` **26 处命中**：定义 1（auth.py:203）+ 文档注释 3（auth.py:206/208 是 docstring）+ import 1（admin.py:7）+ `Depends(require_admin)` **9 处**（admin.py:25,33,44,55,67,80,89,98,110）+ 测试 8（test_admin_perm.py）。**P0 说"引用 10 处"——实际生产消费点 = 9 个端点，全部集中在 `api/admin.py` 一个文件**（P0 数量口径偏差 ±1，不影响结论，但要更正）
- `get_current_user` 非测试命中 **19**：定义 2 处提及（auth.py:138 定义 / auth.py:191 require_auth 依赖）+ docstring 1 + `main.py:343` 注释 1 + **16 处实际消费**，分布 entries.py(7) / files.py(6，含 files.py:473 直接调用而非 Depends) / auth.py(1)
- `can_read_entry` **严重发现：只有 1 个消费点**（entry_service.py:441）+ 1 个定义（:89）+ 1 处测试注释。**即 can_read_entry 并不是统一 L4 判定点**；大量 service 自己散写 `if not is_admin and entry.owner_id != current_user_id`（entry_service.py:1010/1015/1017/806/808/813、share_service.py:51/129/169、team_service.py:86、apikey_service.py:143、api/entries.py:47/392、api/files.py:506-518）——**这是 P0 未点名的第四类同类问题**，须进同类扫描
- `is_admin` 非测试命中 **103**（含 CLI 13、admin_service 12、entry_service 14、api/entries 15、api/files 9、auth/api 7、database 迁移 4、models 2、shares 3、apikey_service 2、team_service 1）。**L3 散布极广，任何 L2 改造都须同批核对这 103 处**

## S0 复核 step 2：代码直读（A1–A13 逐条）
| # | P0 断言 | 复核结果 |
|---|---|---|
| A1 | decode 无 aud/iss/typ | **成立**。`auth.py:112-118` payload 只有 `sub`/`exp`/`iat`；`auth.py:132` `jwt.decode(token, key, algorithms=['HS256'])` 无 audience/issuer 参数 |
| A2 | cookie 分支无类型判别 | **成立**。`auth.py:158-161` 任意 cookie 值直接赋给 `jwt_token`，不走 `_looks_like_jwt` |
| A3 | 失败一律 return None | **成立**。`auth.py:188` 单一 `return None` 出口；require_auth 才转 401 |
| A4 | pv_ 验证后等同 User | **成立**。`auth.py:182-186` `verify_api_key` 返回 user 直接 return，`ApiKey` 对象被丢弃为 `_api_key_obj` |
| A5 | ApiKey 无 scope/用途/audience | **成立**。`models.py:267-308` 字段 = id/user_id/name/key_prefix/key_hash/expires_at/last_used_at/created_at/updated_at。docstring 明写 "permissions equivalent to JWT" |
| A6 | 无 OAuth 表 | 未直查生产 DB（禁触）——**改由 grep 零命中 + models.py 无相关 class 佐证**，标「未直接复核生产表」 |
| A7 | scope 概念不存在 | **成立**（auth.py/_shared.py = 0/0；全仓 scope 命中均为 slowapi 参数或英文注释） |
| A8 | HS256 密钥与会话共用 | **成立**。`auth.py:26-28` `JWT_ALGORITHM="HS256"` + `SECRET_KEY_FILE=~/.peekview/.secret_key`；`create_access_token` 与 `decode_access_token` 同一 key，无 kid/无多密钥轮换入口 |
| A9 | /login 在 FRONTEND_ROUTES 但前端无该路由 | **成立**。`main.py:25` frozenset 含 "login"；`router.ts` 11 条路由无 `/login`（实测 cat 全文） |
| A10 | .well-known 落 catch-all，按 Accept 分裂 | **成立**。`main.py:599-624` `serve_spa_catchall`：`main.py:611` `if not _is_frontend_route(path) and _prefers_json(accept): return await resolve_entry_raw(request, path)`；`_prefers_json`(main.py:28-50) 只有 json 可接受且 html 不可接受才 True |
| A11 | MCP 无 stdio 传输 | **成立**。`grep StdioServerTransport src` 零命中；4 处 `stdio` 全在 `cli/service.ts`（spawn 子进程参数：595/602/609/692）。传输仅 Streamable HTTP |
| A12 | token 原样转发 | **成立**。`client.ts:39` `'Authorization': Bearer ${userToken}` + `X-PeekView-Source: mcp`。**转发点实为 2 处**：`client.ts:39`（request()，业务调用）+ `client.ts:136`（validateToken 反查 /auth/me）——P0 说"单一转发点"，**实为 2 处**，须更正 |
| A13 | 前端无「已授权应用」视图 | **成立**。`SettingsView.vue:72` `validTabs = ['profile','security','apikeys','user-manager']`，无授权管理 tab；`router.ts` 无相关路由 |

**新增发现（P0 未列，须进同类扫描）**：
- **N-a** `can_read_entry` 只有 **1 个消费点**（entry_service.py:441），其余 L4 判断散写在 entry_service:806/808/813/1010/1015/1017、share_service:51/129/169、team_service:86，以及 **api 层直接判**（entries.py:47 `if entry.owner_id == current_user.id or current_user.is_admin`、entries.py:392、files.py:506-518）。**"统一 L4 判定"的现状比 P0 描述的更分散**
- **N-b** MCP `authenticate()` 只查 `pv_` 前缀（server.ts:104），**且 `server.ts:190` 把 `auth.userToken`（客户端原始 token）放进 session 上下文**——A12 的透传在 server 侧也有落点，非仅 client.ts
- **N-c** `FRONTEND_ROUTES` 是**硬编码白名单**，新增前端路由（如 OAuth 授权确认页）必须同步登记，否则 `_prefers_json` 分支会把它当 slug 解析 → 与 A10 同源缺陷
- **N-d** `main.py:322-360` 有全局 API key 中间件，`main.py:343-347` 对 `pv_` **无条件放行**（`return await call_next(request)`），不校验是否签发给 MCP/是否被限权

## 下一步动作（写在这条命令执行前）
- 即将运行：`timeout 300s backend/.venv/bin/python .agate-tmp/p1-s0/probe.py`（预期 30–60s）
  探针内容：隔离数据目录 `.agate-tmp/p1-s0/data`（PEEKVIEW_DEBUG_MODE=1 + 显式 DATA_DIR/DB_PATH），
  跑 3.3 表一/表二/表三 + 3.4 pv_ 全权复现 + U1(disable) + U8(撤销延迟) + U11(登出/改密)

## S0 复核 step 3：隔离实跑（**全部完成**）
探针：`.agate-tmp/p1-s0/probe.py`，数据目录 `.agate-tmp/p1-s0/data`（PEEKVIEW_DEBUG_MODE=1 + 显式 DATA_DIR/DB_PATH）
结果文件：`.agate-tmp/p1-s0/s0-result.json`

**坑记录（避免下游重犯）**：设 `PEEKVIEW_AUTH__SECRET_KEY` 会让 `PeekConfig.__init__`(config.py:436-440) 认为"用户显式配了 auth"→ **跳过 captcha_enabled=False 的 debug 默认**→ 第二个用户注册全部 401 CAPTCHA_REQUIRED。正确做法是设 `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`。

### 3.3 表一（.well-known Accept 分裂）— **P0 结论完全复现**
| 路径 | `Accept: */*` | `Accept: application/json` |
|---|---|---|
| `/.well-known/oauth-protected-resource` | 200 text/html（index.html） | 404 application/json `{"error":{"code":"NOT_FOUND","message":"Entry not found: .well-known/o...` |
| `/.well-known/oauth-authorization-server` | 200 text/html | 404 同上 |
| `/.well-known/jwks.json` | 200 text/html | 404 同上 |
| `/.well-known/anything-at-all` | 200 text/html | 404 同上 |
| `/api/v1/definitely-not-a-route` | 404 application/json `{"detail":"Not found"}` | 同左 |

### 3.3 表二（无效凭证）— **P0 结论完全复现**
- `/api/v1/auth/me`：无凭证 401 / 有效 JWT 200 / 过期 401 / 错签名 401 / 垃圾串 401
- `/api/v1/apikeys`：同上（无凭证 401 / 有效 200 / 过期 401 / 错签名 401 / 垃圾 401）
- `/api/v1/entries`（公开列表）：**全部 200**（含垃圾串）
→ **C8 口径确认**：require_auth 端点正确 401；只有允许匿名端点不可区分。

### 3.3 表三（私有 entry 矩阵）— **P0 结论完全复现**
`/entries/alice-private`、`/download`、`/raw` 三端点行为一致：
| 凭证 | 结果 |
|---|---|
| 无凭证 | 404 |
| 有效 JWT | 200 |
| 过期 JWT | 404 |
| 垃圾串 | 404 |
| 有效 pv_ | 200 |
| 伪造 pv_ | 404 |

### 3.4 pv_ 全权 — **P0 结论完全复现（可删用户）**
`admin1` 用自己 `pv_...` key：`GET /admin/stats` 200 → `GET /admin/users` 200 → **`DELETE /admin/users/3` 204，bob 从 DB 实际消失（count=0）**。对照：管理员 JWT 同样 200（即 pv_ 与 JWT 权限等价性成立）。

### U1（disable 链路）— **P0 断言成立（此前未实跑，本轮已补）**
alice disable 后：旧 JWT → `/auth/me` **401**；`pv_` key → **401**；重新登录 → **401**。三条全部立即可见，无缓存延迟。

### U8（API Key 撤销延迟）— **本轮首次取得数据**
撤销前 `/auth/me` 200 → `DELETE /apikeys/4` 200（4.2ms）→ 撤销后立即 `/auth/me` **401**（往返 2.4ms）。**在 SQLite 单进程下撤销立即生效，无可测延迟**。注：这是单进程 SQLite 的事实，多实例部署下的传播未测。

### U11（登出/改密对已签发 JWT 的影响）— **本轮首次取得数据，且是 P0 未记录的新发现**
- 登出（`POST /auth/logout` 204，仅 `delete_cookie`）后，**旧 JWT 访问 `/auth/me` 仍 200** —— 登出只清浏览器 cookie，不使已签发 JWT 失效
- 改密（`POST /auth/change-password` 204）后，**旧 JWT 访问 `/auth/me` 仍 200** —— 改密不吊销已签发 JWT
→ **这是 C21/D3 撤销语义的真实现状缺口**：现有系统唯一"可使已签发凭证失效"的路径是 **disable 用户**（U1 已验证）。P0 brief 3.4 说"禁用用户这条链路当前是正确的，可作为撤销语义的参照实现"——本轮实测证实，且补充了"登出/改密不是撤销手段"这一反面对照。

## S0 复核 step 4：同类扫描 grep（关键符号全仓）
- `_well-known` 在 src 代码（*.py/*.ts/*.vue）**零命中**（5 处命中全在 `agate-workspace/tasks/TPV0105/` 的旧任务文档里，不构成代码）。**P0 的"零命中需复核"成立**
- `_looks_like_jwt` **5 处**：定义 1（`_shared.py:85`）+ 消费 2（`auth.py:154`、`_shared.py:112`）+ import 1（`auth.py:21`）+ 测试 1（`test_t082_dedup.py` 断言"全局唯一"，**新增判别逻辑时这条测试会变红**）
- `API_KEY_PREFIX` **7 处**：定义 1（`models.py:75` = `"pv_"`）+ 生成 1（`apikey_service.py:69`）+ 判别 4（`auth.py:182`、`_shared.py:106`、`_shared.py:112`、`main.py:343` 硬编码字面量 `"pv_"` **未用常量**）+ import 2
- `_is_global_api_key_auth` **10 处**：定义 1（`_shared.py:90`）+ 消费 6（entries.py:109/412/470/543、files.py:146/540）+ import 2 + 测试 1（`test_t082_dedup.py` BDD-12 断言"全局唯一"）
- `.well-known`：见上，src 零命中
- **MCP 侧 token 转发点 = 2 处**（非 1 处）：`client.ts:39`（业务请求 Authorization）+ `client.ts:136`（validateToken 反查 /auth/me）；`client.ts:222` 是 `fetchEntryRaw` 的**无凭证公网抓取**（只带 `X-PeekView-Source: mcp`，不发 token）——不属转发点但属"绕过后端"的独立取数路径
- `X-PeekView-Source` **3 处**：后端读取 1（`_shared.py:23` `_detect_channel`）+ MCP 发送 2（`client.ts:40`/`:222`）。**这是可被客户端随意伪造的普通 header，当前被用作 channel 归因**（不影响授权，但影响统计口径）

## S0 复核 step 5：**P0 的重大遗漏——已存在第 4 类凭证：Share Token**
P0 3.1 只列了三类凭证（JWT / `pv_` / 全局 master key），**漏了 Share Token**：
- 载体：`?share={token}` query 参数 + `peekview_share_{slug}` httpOnly cookie（`share_service.py:308/319`、`api/entries.py:74`、`api/files.py:171`、`_shared.py:29`）
- 模型：`EntryShare`（`models.py:370-404`）——`entry_id` / `token_hash`(SHA256, unique) / `token_prefix` / **`expires_at`** / **`max_views`** / `view_count` / `created_by` / **`revoked_at`**
- 验证：`share_service.verify_share_token`(:188) / `verify_share_cookie`(:234) —— 校验 `revoked_at IS NULL` + `expires_at` + `max_views`，**每次验证同步 `view_count+1`（有状态）**
- 消费点：`entries.py:299`(?share= 分支)、`entries.py:332`/`558`(cookie)、`files.py:527`/`567`(cookie)

**为什么这是重大发现**：`EntryShare` **在结构上已经是一个 Grant**（资源范围 + 过期 + 用量上限 + 创建者 + 可撤销 + 有状态校验），和 D3「撤销机制」、C13「Grant 与 Client 关系」、C21/C22「撤销生效保证」要建的东西是同一套语义，只是**粒度绑死在单个 entry、且没有 scope/client 概念**。P0 的 A6「无任何 OAuth 相关表」字面成立，但**"无 Grant 类持久化基础"这个推论不成立**——需要 S1 明确回答"是复用/泛化 EntryShare，还是另建 Grant 表"，否则会出现两套语义近似的撤销模型。这是须进 P1 隐含需求 + S1 待答问题（不是推翻 D1/D4，故不标 NEED_CONFIRM）。

## S0 复核 step 6：Share Token 生命期实跑（隔离环境）
隔离 DB，alice 建私有 entry `priv1` + 建 share：
- 无 share：`GET /entries/priv1` → **404**
- `?share={token}`：→ **200**
- `?share={token}` on `/raw`：→ **200**
- `POST /entries/priv1/shares/revoke {share_ids:[1]}` → **200 `{"revoked_count":1}`**
- 撤销后 `?share={token}` → **404**
→ **Share Token 已验证为「有状态、可撤销、撤销立即生效」的 Grant 类凭证**。这直接证明 D3「无状态 Token 无法即时作废」并非本代码库的普遍约束——**已存在一个撤销零延迟的参照实现**（与 U8 API Key 撤销、U1 disable 用户并列，共三条）。

## S0 复核 step 7：测试基线实测（更正 project.md 数值）
- 后端 collect-only：**1226 tests**（`pytest --collect-only -q` 求和）
- `project.md:28` 写「~1068 passed」→ **已漂移**（偏差 158）。TPV0104 记录的 1205 也偏低。**P5 引用基线时须实测，不得沿用 project.md 数值**
- 认证相关 6 个测试文件实跑：**140 passed, 1 skipped, 0 failed**（exit 0，`-p no:warnings`）
  `test_auth.py + test_apikey.py + test_admin_perm.py + test_security.py + test_t082_dedup.py + test_share_security.py`
- E2E 基建：`frontend-v3/e2e/` **46 个 spec**，`playwright.config.ts` 有 2 个 project（Desktop Chrome / Pixel 5），**刻意不配 webServer**（依赖运行中的 :8888）。CDP 端点 `CDP_ENDPOINT` 可选。→ **U6 部分成立**：基建存在且规模不小，但 spec 目录内**无任何 auth/oauth 类 spec**（`t079-auth-consistency.spec.ts` 是最接近的，验证登录态一致性）

## S0 复核 step 8：58 API 全量清单 + MCP 6 工具映射（D4 的前置表所需原料）
实跑 `app.openapi()`：**TOTAL 58**，与 P0 完全一致。分布：admin 9 / entries 16 / teams 8 / auth 7 / apikeys 4 / config 3 / captcha 3 / stars 2 + 非业务 6（`GET /`、`/health`、`/llms.txt`、`/metrics`、`GET /{path}`、`GET /{slug}/raw`）
→ **更正 P0 3.7 的表**：P0 写 "root 6 / entries 16 / admin 9 / teams 8 / auth 7 / apikeys 4 / config 3 / captcha 3 / stars 2" 合计 58 ✓，但 "root 6" 实为「`GET /` + `/health` + `/llms.txt` + `/metrics` + `GET /{path}`(SPA catch-all) + `GET /{slug}/raw`(短链)」。**其中 `GET /{path}` 与 `GET /{slug}/raw` 是 catch-all 路由——新增任何 `.well-known` 端点都会与之冲突**（A10 同类）

MCP 6 工具 → 后端 API 映射（`tools/index.ts` + `client.ts`）：
| MCP 工具 | 模式 | 调用 | 后端 API |
|---|---|---|---|
| `create_entry` | remote | `client.createEntry` | `POST /api/v1/entries` |
| `publish_files` | local | （内部走 createEntry 覆盖路径） | `POST /api/v1/entries` |
| `get_entry` | 通用 | `client.getEntry` + `fetchEntryRawAuthenticated` | `GET /entries/{slug}` + `/raw` |
| `list_entries` | 通用 | `client.listEntries` | `GET /api/v1/entries` |
| `delete_entry` | 通用 | `client.deleteEntry` | `DELETE /entries/{slug}` |
| `list_teams` | 通用 | `client.listTeams` | `GET /api/v1/teams` |
→ **MCP 覆盖面只到 6 个 API（约 58 的 10%）**：不含 admin(9) / apikeys(4) / auth(7) / stars(2) / shares(3) / files 子路径(3) / teams 写操作(5) / config(3) / captcha(3)。**D4 要求「Scope 粒度由 58 API × 6 工具 × 风险推出」，本轮已备齐原料，但粒度决策仍属 S1（P1 不拍板）**
→ `fetchEntryRaw`（client.ts:206）是**无 token 的公网抓取**（供 MCP 反向取任意 host 的公开 entry），不在 6 工具映射中，但属 MCP 的出站路径，S4 须纳入威胁面

## S0 复核 step 9：测试基线三端实测（**全部实测，非引用**）
| 端 | 命令 | 结果 |
|---|---|---|
| 后端 | `pytest backend/tests --collect-only -q` | **1226 tests** 可收集 |
| 后端（认证子集） | `pytest test_auth/test_apikey/test_admin_perm/test_security/test_t082_dedup/test_share_security` | **140 passed, 1 skipped, 0 failed**（exit 0） |
| 前端 | `npx vitest run` | **128 files passed / 1531 passed, 4 skipped（1535）**，exit 0 |
| MCP | `npm test`（vitest 18 files） | **18 files / 278 passed**，0 failed |
| lint | `backend/.venv/bin/ruff` | ruff **0.15.22**（project.md 写 0.15.18、dispatch-context 写 0.15.18/0.15.22 混用 → 实为 **0.15.22**） |
| 前端工具链 | vue-tsc **2.2.12** / vitest **1.6.1** / node **v24.22.3** |
→ project.md:28 的「后端 ~1068 / 前端 ~1215」**两处均已漂移**（实为 1226 / 1531）

## S0 复核 step 10：额外实测（P0 未覆盖，补进同类扫描）
1. **CSRF 保护存在性**：`csrf|xsrf` 在三处 src **零命中**。Cookie 均为 `samesite="lax"`（`api/auth.py:110/168`、`share_service.py:312/323`）。→ **C25 是"要新建"而非"要加固"**，现状只有 SameSite=Lax 单一防线
2. **`is_api_key_auth` 旁路**：`entry_service.py:997` `if is_api_key_auth: return self.delete_entry_by_api_key(slug)` —— 该分支**完全跳过 owner 检查**（docstring 明写 "bypasses owner checks — API Key holders can delete any entry, including owner_id=NULL legacy entries"）。但实跑发现：`is_api_key_auth` 只由 `api/entries.py:454` 用 `global_key_auth`（即 **global master key**）赋值，**用户级 `pv_` 不触发**：
   - bob 用自己的 `pv_` 删 alice 私有 entry → **404**（被 L4 挡住）
   - bob 用 JWT 删 → **404**
   - alice 用自己 `pv_` 删 → **200**
   → **结论：`pv_` 的越权面在 entry 删除上是"以 owner 身份"，不是"跨 owner"**。但 `global_key_auth`（master key）确实能删任意 entry——这是 P0 未记录的独立旁路，须进同类扫描
3. **`ApiKey` 撤销实测** 见前（U8）；**share token 撤销** 见 step 6
4. **MCP 测试与 `pv_` 耦合面**：13 个 MCP 测试文件涉及 `pv_`/`authenticate`（client/server/tools/e2e/integration 等），**改 `server.ts:104` 的前缀判别会连带这些测试**
5. `.agate-tmp/` 已被 `.gitignore:105` 覆盖 → 探针产物不会进 commit ✓

## 下一步动作（写在这条命令执行前）
- 即将写 `P1-requirements.md`（先写 Header frontmatter + 正文，再用 agate-md-field-set 写机器字段）
- 预期：文件 ~600 行，44 条 BDD，随后跑 check-frontmatter

## 产出完成
- 已写 `P1-requirements.md`（875 行 / 65 KB）
- frontmatter 由 `agate-md-field-set.py` 写入（**未手写**）：risk_level=high / phases=P1..P8 / packages=4 个 / domains=4 个 / ceremony=full / change_type=refactor / ui_render_shape=layout / ui_ux_dimensions=布局结构 交互行为 视觉呈现
- `check-frontmatter.py` → **EXIT=0**
- BDD **44 条**（BDD-1..BDD-44），编号连续无跳号、格式全为 `#### BDD-NN:`；程序化校验：无缺号、无引用未定义 BDD、无定义未引用
- `check-pruning.py` → **EXIT=0**（0 mismatches）
- `check-gate.py P1` → EXIT=1，唯一原因 `P1-review.md 不存在`（**评审 subagent 的产出，不在 analyst 职责内**）；`_gate_p1_vision_capability`（读得 available）与 `_gate_p1_ui_shape` 两项机械检查均通过

## 自检清单对照（dispatch-context「门槛」节）
| 门槛 | 状态 |
|---|---|
| P1-requirements.md 存在且非空 | ✅ 875 行 |
| ≥1 条 BDD + `#### BDD-NN:` 连续 | ✅ 44 条，1..44 连续 |
| 同类扫描结论（命中清单 + 逐条判定） | ✅ §4（8 小节，含 6 处判别点、9 个 require_admin、16 个 get_current_user、1 个 can_read_entry + 8 处散写、103 处 is_admin、Share Token、CSRF、测试耦合面） |
| P0-brief 时效性质疑已落盘 | ✅ 无漂移 + 3 处数值偏差就地更正（D-a/b/c） |
| 无未决 NEED_CONFIRM | ✅ `[NO_NEED_CONFIRM]`，2 条 SUGGEST 已自行采纳 |
| frontmatter 含 8 项必填 + vision 条目 | ✅ vision tri-state 实测可被 gate 读为 `available` |
| check-frontmatter 通过 | ✅ EXIT=0 |

## 环境隔离最终确认
- 全部实跑使用 `.agate-tmp/p1-s0/`、`p1-share/`、`p1-cross/`、`p1-oapi/`、`p1-dbg*/` 下的独立数据目录
- **`[PROD_NOT_TOUCHED]`**：生产 DB `~/.peekview/peekview.db` mtime = 2026-11-29 03:28:54，**早于**本会话首个产物（03:30:28），证明未被本会话修改；未启动/停止 :8080；未使用 pipx
- `.agate-tmp/` 由 `.gitignore:105` 覆盖，探针产物不进 commit

---

# 修复轮（第 2 轮）—— 依 P1-review.md 的 7 BLOCKER + 6 WARNING

## 前置复核（主 Agent objective_info 中的未验证断言，我自己重测）
- **W-3 复核**：`grep -c "require_admin" backend/tests/test_admin_perm.py` = **13**（P1 §4.1 写 8 → 确为错，评审的 13 成立）
- **W-2 复核**：`grep -n '"pv_"' backend/peekview/main.py` → 仅 `:345`（`x_api_key.startswith("pv_")`）与 `:351`（`token.startswith("pv_")`）两处；`:343` 是注释行 `# Pass through user-level API keys (pv_ prefix) ...`。**评审的"两处"成立，P1 少算一处**
- **W-7 复核**：`entry_service.py:97` `if entry.is_public or is_admin: return True` —— admin 确实直接短路 L4（评审成立）
- **W-8 复核机制**：`agate-md-field-set.py explain suggest_resolved` → 来源 `SCHEMAS[P1-requirements.md].migrated_keys`；但 `set` 与 `append` 均被拒（它在 `NO_FALLBACK_LIST_FIELDS` 内，`_append_only_fields` 拦截 set；`_require_list_field` 因其不在 declaration_fields 拦截 append）。**⇒ 该字段无工具写入通道，只能手写 frontmatter**（与 dispatch 给的"用 agate-md-field-set 写"不符，已按工具实际行为处理）
- **BLOCKER-1 落地路径实测**：`git check-ignore -v scripts/probe-runtime-baseline.py` → exit 1（未被忽略，可入库）；`backend/pyproject.toml` `[tool.pytest.ini_options]` `testpaths=["tests"]`、`python_files=["test_*.py","*_test.py"]` ⇒ 非 `test_*` 命名的脚本不会被收集；`Makefile:191` 的 `lint` 只扫 `backend/peekview/ tests/`（`scripts/` 不在 ruff 面内）。既有先例 `scripts/audit-utc-semantics.py`（"**不是 pytest 用例**"的一次性审计脚本）。**⇒ 选 `scripts/probe-runtime-baseline.py`**

## BLOCKER-7 已修（机械硬阻断，先修）
- 改动点 1（原 `:677`）：`**无任何未决 \`[NEED_CONFIRM]\`**。` → `**无任何未决的待人工确认项（NEED_CONFIRM 标记）**。`
- 改动点 2（原 `:862`）：`不标 \`[NEED_CONFIRM]\`` → `不标待人工确认标记（NEED_CONFIRM）`
- **保留不动**：`:46` 与 `## 6. 待确认清单` 下的两处 `[NO_NEED_CONFIRM]` 行首声明（gate 靠它判"无待确认项"）
- 复核：`grep -c "\[NEED_CONFIRM\]"` = 0；`grep -c "\[NO_NEED_CONFIRM\]"` = 2

## BLOCKER-1 已修（BDD-1 判定基准缺失 + 脚本不在仓库）
**做了两件事，不是只改措辞**：
1. **新写受 git 跟踪的探针** `scripts/probe-runtime-baseline.py`（`git status` = `??` 未忽略；`git check-ignore` exit 1）。落地前按 objective_info「未验证断言 5」逐个实测路径副作用：
   - `backend/pyproject.toml` `[tool.pytest.ini_options]`：`testpaths=["tests"]` + `python_files=["test_*.py","*_test.py"]` ⇒ 非 `test_*` 命名的脚本**不被收集**
   - 实测后端 collect 总数：**加脚本前后都是 1226**（未抬高基线）
   - `Makefile:191` `lint` = `ruff check peekview/ tests/` ⇒ `scripts/` 不在 ruff 门禁面（但仍主动跑了 ruff，`--fix` 掉 2 个 F541，现 All checks passed）
   - 既有先例 `scripts/audit-utc-semantics.py`（TPV0102，同为"一次性审计脚本、非 pytest 用例"）
2. **BDD-1 拆成两类可判定产物**：运行时可观测项（58 API / `.well-known` 双配置 / 三类撤销时序 / 48 格矩阵）+ 静态事实项（A1–A13 以 grep+AST 断言 + 期望值核验，**不是"运行探针生成结论"**）。实测 **19 条静态断言全 PASS**、58 API=58、矩阵实测 48 格、脚本 exit 0。
   - A12 首版断言写错（期望"2 处 `Bearer ${userToken}`"），实跑 FAIL→发现第二处转发点是 `validateToken(token)` 用 `Bearer ${token}`（不同变量名）。已改为按"转发点清单"断言 `['request/userToken','validateToken/token']`。

**探针跑出的两个新事实（P1 首轮没有，已写入正文）**：
- `PEEKVIEW_SERVER__API_KEY` 已设时 `.well-known/*` 两种 Accept 都 **401**（中间件层拦截）。→ W-10 有了实测依据。
- `server.api_key` 为空时，**无凭证 / 过期 JWT / 错签名 JWT 的 `DELETE /entries/{slug}` 均返回 200 且资源真被删**（`api/entries.py:477` `allow_local = no_server_auth and current_user is None` → `entry_service.delete_entry` 首行 `if allow_local: return entry_service.delete_entry_by_api_key(slug)` 跳过 owner 检查）。已实测三次确认（owner 随后重读 404）。→ 登记为 §1.2 表四 ※ 注 + §7 Q15。

## BLOCKER-2 已修（BDD-2 判定基准缺失）
- 选**修法①**（补齐矩阵），不选②（收窄），理由：②仍要求正文给出 N 与格点清单，工作量与①相同，但①能让 P6 直接对照具体期望值，且顺带暴露了上面那个 `allow_local` 发现。
- §1.2 新增**表四：48 格矩阵**（4 凭证态 × 3 资源 × 4 路径），逐格写实测状态码。
- 统一了两张表的口径（评审「跨条一致性专项」点名的问题）：表三 = 18 格"私有 × 6 凭证 × 3 端点"（穷举凭证种类），表四 = 48 格"资源 × 凭证态 × 操作路径"（穷举操作路径，含写/删）。**明确写 BDD-2 以表四为基准**。
- 观测配置写死并说明必要性：`RATE_LIMIT_ENABLED=0`（否则 48 格同分钟发 >60 次写请求撞 429 —— 首版探针就踩了，矩阵里出现 16 个 429，与"权限拒绝"不可区分）、`API_KEY` 未设、`CAPTCHA_ENABLED=0`。
- team entry 的前置改成"A 建 team、B 为非 owner 成员"→ 这样"成员可见但非 owner"才可观测（首版是 A 自己建 team，读到的是 owner 语义）。

## BLOCKER-3 已修（BDD-28 全称否定断言）
- 改为两条可机械断言：①`PRAGMA foreign_key_list(<as_table>)` 中指向 `users` 的外键 `on_delete ≠ CASCADE`；②删 `users` 一行后 AS 表对应行仍在且应用层给明确错误。命令与读列位置写死。
- 给出可参考的现状基线（实测）：`entry_shares` 对 users/entries 的两条外键均 `NO ACTION`；而 `entries.owner_id`、`team_members.user_id` 为 `CASCADE` —— 明确"本条只约束 AS 新增三表，不回溯要求改既有表"。
- `[PROD_NOT_TOUCHED]`：PRAGMA 查询只在 `.agate-tmp/p1-r2/fk/` 的隔离 DB 上做（`PRAGMA foreign_keys=0`、`integrity_check=ok`）。

## BLOCKER-4 已修（C25/CSRF 无 BDD）
- **新增 BDD-45**（§3.13，追加在末尾不重排）：跨站请求被拒 + 不产生任何 Grant + **不得仅以 `SameSite=Lax` 算通过**。
- 判据强度设计（objective_info「未验证断言 4」说具体断言由我定）：要求①**在显式携带受害者 Cookie 的前提下**构造跨源请求（排除"浏览器没带 Cookie 所以侥幸通过"）；②存在 SameSite 之外的**服务端校验点**，且**移除/篡改该校验后同一请求变为成功**（反向对照，证明机制是原因而非巧合）。与 BDD-30/31/32 的"反例对照"同形态。
- §10 的 C25 行改指 BDD-45；§4.7 结论段改写（首轮写"转成 §7 Q8 待答问题 + P6 逐条验收"= 无验收，已点明）。
- **复核"无遗漏"这句话的其他同类缺口**（dispatch 要求）：C7/C31 也属"落 P2/P8"，已把它们从"有 BDD"里拆出来单列——覆盖结论改写为「30 项有行为 BDD + 2 项明确下游文档落点（C7→P2 设计文档 / C31→P8 文档清单）」，并写明**C7/C31 不得被计入 P6 的 BDD PASS 总数**。

## BLOCKER-5 已修（change_type: refactor 错误声明）
- frontmatter `change_type: refactor` 行**已删除**（`change_type in fm` = False）。
- 机制说明：`agate-md-field-set.py remove change_type refactor` **不支持删除标量字段**——报 "不在本文件契约字段中"（remove 只处理 declaration_fields 的列表项）。按 dispatch 授权，这是"唯一允许手工编辑 frontmatter 的例外"，删后重跑 `check-frontmatter.py` = **exit 0** 已验证。
- §8.1 表格的 `change_type` 行已删除，改写为一段说明（为何删除、删后 P3 走功能任务口径）。

## BLOCKER-6 已修（packages 与发版单元不对齐）
- frontmatter `packages` 改为 `[peekview, mcp_server, frontend-v3, docs]`（用 `agate-md-field-set.py set packages 'peekview mcp_server frontend-v3 docs'`，**空格分隔**才对——逗号分隔会被当成单个字符串元素，已实测）。
- §8.1 加**「发版单元说明」**块：明确「独立发版单元 = `peekview`、`mcp_server` 两个；`frontend-v3`/`docs` 为受影响模块、无独立版本槽，`bump_type` 随主包」，并逐包给出证据（pyproject name / package.json name / VERSIONS.json 键 / Makefile ship 判定分支）。**P8 releaser 不会误以为要跑 4 个独立发版。**
- §8.2 的 P7 行同步改（4 个模块做核对面、2 个发版单元），避免只改 frontmatter 留正文残留。

## WARNING 6 条（W-2/W-3/W-4/W-5/W-7/W-8/W-10）

### W-2 已修（main.py `pv_` 硬编码实为两处）
- 自己 grep 复核：`grep -n '"pv_"' backend/peekview/main.py` → **仅 `:345`**（`x_api_key.startswith("pv_")`）与 **`:351`**（`token.startswith("pv_")`）。`:343` 是注释行 `# Pass through user-level API keys (pv_ prefix) ...`。评审成立。
- §4.2 的 `API_KEY_PREFIX` 行改写为"8 处（定义1+生成1+判别4+import2）+ 另有 2 处硬编码字面量"，并**在同类扫描里体现漏改风险**：`:345`（X-API-Key 载体）与 `:351`（Bearer 载体）是两段独立代码，只改一处会让两种载体行为分裂——而 BDD-38 恰好要求两种载体都必须成功。
- §4.2 结论段、§2.6.3、§4.3 docstring 行的 `main.py:343` 引用全部同步改正。

### W-3 已修（require_admin 测试数 8 → 13）
- `grep -c "require_admin" backend/tests/test_admin_perm.py` = **13**。评审成立，P1 首轮写 8 是错的。
- §4.1 测试行改为 13 并加一句口径更正（说明不影响"生产消费点集中单文件"的核心结论，但 P5 引用该文件时须按 13 计数）。

### W-4 已修（BDD-22 双出口不自洽）—— 选单出口改写，不拆号
- 改写为**差分断言**：先 Grant 生效时对固定请求集合 S 记一遍放行结果，撤销后再记一遍，**逐格看前后差分**。只允许三种差分 PASS（放行→拒绝 / 放行→放行 / 拒绝→拒绝），第四种「拒绝→放行」为 FAIL；并额外要求"用该 Grant 自身凭证"的请求必须落在"放行→拒绝"。
- 这样把首轮那两句矛盾的话统一成一条可二值判定的性质：**撤销只能收紧、不能放宽**。同时不再预测"其他凭证该不该成功"（那取决于该凭证自身授权范围，P1 不该替它拍板），也**不需要定义"Grant 专属操作"**（首轮未定义）。
- **未拆成 BDD-22a/22b 的理由**（已在正文写明）：拆号会使 BDD 标题数变 46，与本次门槛固定的 45 冲突；dispatch 明确允许"等价地改写为单出口可判定形式"这一分支，故取该分支。P2 若需按凭证类型细分可再拆。

### W-5 已修（BDD-44 偏离强制句式）—— 取方式②
- Given 改为「按项目文档执行 seed **并完成文档记载的授权步骤**」，并把该授权步骤**登记为交付物**（挂靠 §8 的 P8 文档清单 C31 项）；另写明本条前置要求"文档 seed 章节必须包含如何产生至少 1 条可见授权记录"。
- 我自己复核了 `scripts/seed-debug.py`：`grep -nE "oauth|grant|授权"` = **0 命中**，只建 users/entries ⇒ 单跑 `make debug-seed` 得空态，评审成立。
- **不取方式①（改 seed 脚本直接造 grant）的理由**（已写入正文）：那会让 seed 依赖 OAuth 已实现，而 OAuth 是本任务要新建的能力——seed 脚本在当前仓库跑不通、要等 P4 后，形成循环依赖。

### W-7 已修（BDD-32 与现状 admin 短路冲突未预告）
- 先复核：`entry_service.py:97` `if entry.is_public or is_admin: return True` —— admin 确实直接短路 L4。
- BDD-32 **判据一字不动**（守住"不得推翻"第 4 条），只在其下加一条"⚠️ 本条与现状冲突"预告：说明 P0 §8.3 I3 与"现有 admin 短路 L4"是两个不同约束，**P2 必须定义 admin 在 I1–I3 合取模型中的位置**。
- 同时落两处下游：新增 **§7 Q16**（admin 在合取模型中的位置：旁路还是可满足因子）+ §11 的 8.3 行补交叉引用。

### W-8 已修（frontmatter 缺 suggest_resolved）—— 工具无写入通道，按实际行为处理
- **实测工具链**：`agate-md-field-set.py explain suggest_resolved` 说来源是 `SCHEMAS[P1-requirements.md].migrated_keys`，但 `set` 被拒（"是仅登记/需 append 的字段"，因它在 `NO_FALLBACK_LIST_FIELDS`）；`append` 也被拒（"不在本文件契约字段中"，因它不在 `level-1.yaml` 的 `declaration_fields`）。**⇒ dispatch 说的"用 agate-md-field-set 写入"在此字段上不可行**，两命令实测均报错。
- 已手工写入 frontmatter（与删 `change_type` 同类的例外情形），两条描述**逐字取自正文 `[SUGGEST: ...]` 行**（用 `agate_common.extract_marker_desc` 提取后粘贴，确保 gate 的 `desc not in resolved` 逐条匹配能命中）。
- 结果：`check-gate.py P1` 的 stderr **不再出现 "2 个 SUGGEST 项" WARNING**（之前有）。

### W-10 已修（BDD-16/17/18 缺部署配置前提）—— 先实测再写判据
- 复跑确认评审的附带发现：设 `PEEKVIEW_SERVER__API_KEY` 后 `.well-known/*` 在中间件层即 **401**，两种 Accept 都观测不到 §1.2 记录的 200-HTML / 404-EntryNotFound。**我用两个独立 app 实例在同一进程内先后观测闭合了这条**（未设 → 200/404；已设 → 两种都 401）。
- 三条 BDD 各加"两种配置分别验收"的 Given，并把**两种配置下的现状 FAIL 表现分别写清**（未设时是 Content-Type/404 问题，已设时是 401 问题）——这样 P6 不会因只测一种配置而得假阳性。
- BDD-17 的"与 BDD-16 必须分列"说明保留（守住"不得推翻"第 2 条，未合并成一条）。
- §12 的 U9 行从"未验证"升级为"已实测"，并**拆成两行**：`.well-known` 的配置依赖已闭合（已接入 BDD 判据）；`pv_` 全权在生产配置下的表现仍未验证（避免把两件事混为一条）。

## 另补 Q14（评审 D-c 的下游传导缺口）
- §7 新增 **Q14**：「`EntryShare`/share token 在 I1–I3 合取模型中的位置：是否需要引入 scope？若不需要，I2『缺省拒绝』如何与其既有放行行为共存？」
- 写清了为什么 P1 不能替答：share token 是**无 scope 但能读私有资源**的既有路径、当前行为 = 放行；若判其属 Grant 类，I2 与它直接冲突（按 I2 今天就该被拒，但现状 200）。这是 P0 U14「无 scope = 无限 scope 默认值」的未闭合处。
- 另**主动**新增 **Q15**（`allow_local` 旁路收口与否）——探针实测发现，属既有安全面且与本任务同域。

## 未照修 / 偏离 dispatch 的项（须主 Agent 裁决）
1. **W-4 未拆成 BDD-22a/22b**（改单出口差分形式）—— 因拆号会突破"45 条"门槛。理由已写入正文与上文。
2. **W-8 未用 agate-md-field-set 写入** —— 该字段 set/append 双通道实测均被拒，改手写 frontmatter（与删 change_type 同类的例外）。
3. **W-1（is_admin 逐文件分布）未修** —— dispatch 只指定 6 条 WARNING（W-2/3/4/5/7/8/10，实为 7 条），W-1 不在其中。但我复核出一条比评审更强的结论：评审说"总量 103 成立"，实测 `grep -rho "is_admin" | wc -l` = **141**（出现次数口径），而 `grep -rn | wc -l` = **103**（字面行口径）。**两个口径都成立，但 P1 §4.5 的逐文件分布用的是"字面行"口径却写着"103 处命中"，与出现次数口径的 141 混用**。因不在必修清单内，本次未改 §4.5 数字，仅在此登记，建议下一轮处理。
4. **W-6（隐含面 4 项无可判定断言：迁移回滚/多实例传播/时区/并发）未修** —— 不在 dispatch 指定的 6 条内。其中"迁移回滚"与 C31 同类，已在 §10 的 C31 行写明落点是 P8 文档清单（不再宣称"有 BDD"）。
5. **W-9（BA9/23/29/30/31/39 多变体应拆号）未修** —— 不在指定清单内；且拆号会使 BDD 数远超 45，与门槛冲突。评审自身的判定是"可二值判定故不阻断"，建议 P2 前再议。

## 门槛自查（dispatch 7 项，逐项实测）
| # | 门槛 | 实测值 | 判定 |
|---|---|---|---|
| 1 | `grep -c "\[NEED_CONFIRM\]"` = 0 | **0** | ✅ |
| 2 | `grep -c "\[NO_NEED_CONFIRM\]"` ≥ 1 | **2**（`:46` 与 §6 `:675`，两处行首声明均保留） | ✅ |
| 3 | `check-frontmatter.py P1` exit 0 | **exit 0** | ✅ |
| 4 | `check-pruning.py <task_dir>` exit 0 | **exit 0**（`RECONCILE SUMMARY: 0 mismatches across 0 fields`） | ✅ |
| 5 | BDD 标题 `^#### BDD-[0-9]+[a-z]?:` = 45 且连续无跳号 | **45**；序列 `1 2 … 45` 连续无缺 | ✅ |
| 5b | `grep -nE '^#{1,6}\s*\**BDD-' \| grep -vE '^[0-9]+:#### BDD-[0-9]+[a-z]?:'` 为空 | **空**（exit 1 = 无匹配） | ✅ |
| 6 | `change_type` 已删；`packages` = `[peekview, mcp_server, frontend-v3, docs]`；`suggest_resolved` 已填 | `change_type in fm` = **False**；packages = **['peekview','mcp_server','frontend-v3','docs']**；suggest_resolved = **2 条** | ✅ |
| 7 | `check-gate.py P1` 仍 exit 1（预期，因 review 仍 needs-revision） | **exit 1**，唯一 stderr = `P1-review.md frontmatter status 非 approved（当前: needs-revision）`。**SUGGEST WARNING 已消失**（W-8 生效） | ✅ 预期内 |

**额外验证（不属于门槛，但用来证明 BLOCKER-7 真的修好了）**：在 `.agate-tmp/p1-r2/gatecopy/` 副本里把 `P1-review.md` 的 `status` 改 `approved` + 拷入 `.state.yaml`（带 `judge.enabled: true`），跑 `check-gate.py P1` → **exit 2**（通过）。即：**除了待评审这一项，P1 的其余机械门槛已全绿**，不再有 BLOCKER-7 式的独立硬阻断。
（副本已删除，未改动真实 `P1-review.md`。）

**BDD 结构附加自检**：45 条 BDD 逐块统计 `^- Given /^- When /^- Then` → **45/45 = (1,1,1)**，无一条含多场景。

## 环境隔离确认
- 全部实跑在 `.agate-tmp/` 下：`p1-r2/`（探针输出/中间验证）、`p1-r2/dbg*`、`p1-r2/fk`（已清理）、`p1-r2/gatecopy`（已清理）；探针默认目录 `.agate-tmp/probe-baseline/`。
- **`[PROD_NOT_TOUCHED]`**：未访问 `:8080`、未读写 `~/.peekview/`、未用 pipx。佐证：`~/.peekview/peekview.db` 的 mtime 仍为 **11月 29 03:28**，早于本会话全部动作。
- 唯一新增入库文件：`scripts/probe-runtime-baseline.py`（`git status` = `??`，未被忽略）；另有 `P1-requirements.md` 就地修订 + `P1-progress.md` 追加。

## 交付摘要
- 产出：`P1-requirements.md`（**1009 行**，45 条 BDD，编号 1–45 连续）
- 新增入库：`scripts/probe-runtime-baseline.py`（可复跑基线探针，exit 0）
- 7 BLOCKER 全修；指定 WARNING 7 条（W-2/3/4/5/7/8/10）全修；另补 §7 Q14（指定）+ Q15/Q16（主动）
- 3 项偏离已在上文「未照修 / 偏离 dispatch 的项」逐条写明理由，交主 Agent 裁决
