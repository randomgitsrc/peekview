---
phase: P1
task_id: TPV0107
type: problems
parent: P0-brief.md
trace_id: TPV0107-P1-20261129
status: draft
created: '2026-11-29'
agent: analyst
risk_level: high
phases:
- P1
- P2
- P3
- P4
- P5
- P6
- P7
- P8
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
ceremony: full
ui_render_shape: layout
ui_ux_dimensions:
- 布局结构
- 交互行为
- 视觉呈现
suggest_resolved:
- 推荐把 Share Token 纳入统一凭证/授权模型（而非视作独立的分享功能），理由见 §4.6——它已具备 Grant 的五项结构特征且撤销零延迟，若另建一套
  Grant 将产生同端内双语义漂移。已采纳，转成 BDD-5 的覆盖判据。
- 推荐 C22 的撤销延迟判据写成「测量脚本可用 + 报告含方法/实测值/环境三字段」，不写具体毫秒阈值，理由：D3 未裁决撤销机制，先写数值会在 S1 裁决后自相矛盾（P0
  U4 已承认阈值未定）。已采纳，转成 BDD-21。
prod_touched: false
---
# P1-requirements — TPV0107 PeekView 统一访问认证与 MCP 授权体系建设

> 本文件是**需求基线（活基线）**。P2–P8 不得直接修改；变更须主 Agent 明确批准并在变更处标 `[BASELINE_CHANGE: 理由]`。
> 输入：`P0-brief.md`（641 行）+ `P1-dispatch-context-analyst.md`（435 行，含 12 条强制约束与 objective_info）+ 项目 `AGENTS.md` + `agents/project.md`。
> 本文件把 P0 的 **C1–C32** + **W1–W6** + **D1/D4/8.3 已定决策** 转成 **45 条可二值判定 BDD**，并落盘 S0 独立复核、同类扫描、裁剪声明、能力声明。
>
> **P1 不定义"怎么做"**：全文不出现具体库选型、表结构、scope 字符串。D2–D3、D5–D12 的**答案**留给 S1/P2；P1 只把它们转成"必须被回答的问题"（§7）。

`[NO_NEED_CONFIRM]`

**P0-brief 时效性：已核对 P0-brief 时效性，无漂移**（详见 §0）

---

## 0. P0-brief 时效性质疑（强制第一步，已执行）

对照 P0 卡片「P0-brief 时效性自检（漂移判据）」的严重 3 条逐条排查：

| 判据 | 排查结论 |
|---|---|
| 1. `task` 目标方案本身不再成立 | **不命中**。目标（统一认证/授权关系 + OAuth 作可选能力）与当前代码现状一致，S0 复核未发现使该目标失效的技术前提 |
| 2. `executor_env` 平台/运行时前提不再成立 | **不命中**。`platform: DSH`、`has_local_runtime: true`、回环可完成开发验证——本轮全部隔离实跑成功（§1.3） |
| 3. `known_risks` 中"已解决前提"实际未解决 / 已被他任务解决 | **不命中**。R1–R8 全部仍成立且无重叠任务（TPV0097/0098/0071 仍停在 P0 `pending-start`，未触及认证域；TPV0105 CANCELLED、TPV0106 已 revert） |

**结论：无漂移**（不写 `[P0_STALE]`）。

但 S0 复核发现了 **3 处 P0 记录的数值/口径偏差**（属轻微、不影响方案选择，就地更正如下，不阻塞）：

| # | P0 原表述 | 复核实测 | 处理 |
|---|---|---|---|
| D-a | 「`require_admin` 被引用 **10 处**」（§3.5、known_risks） | 实际生产消费点 = **9 个端点**（全部在 `api/admin.py`），另有定义 1 + docstring 2 + import 1 + 测试 8 | **按 9 处计**；不影响"集中单文件"这一关键判断 |
| D-b | 「`client.ts` token 原样转发（**单一转发点**）」（§3.6、objective_info） | 实为 **2 处**：`client.ts:39`（业务请求）+ `client.ts:136`（`validateToken` 反查 `/auth/me`） | **按 2 处计**，并补第三类出站路径 `client.ts:222`（无凭证公网抓取，不发 token） |
| D-c | 「生产 DB 16 张表，**无 OAuth 相关表**」→ 推论"无 Grant 类持久化基础"（A6/U10） | A6 字面成立（无 OAuth 表），但 **`EntryShare`（`models.py:370-404`）在结构上已是一个 Grant**：资源范围 + `expires_at` + `max_views` + `created_by` + `revoked_at` + 有状态校验（见 §2.6） | **标为 S1 必须回答的问题**（§7 Q3），不推翻 D1/D4 |

> 另：`project.md:28` 测试基线「后端 ~1068 / 前端 ~1215」两处均已漂移，实测为 **1226 / 1531**（§1.4）。P5 引用基线须实测。

---

## 1. S0 现状确认（独立复核，非引用 P0 结论）

> 方法：代码直读（带行号）+ 隔离实跑（`.agate-tmp/p1-s0/probe.py`，`PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH` 指向项目内临时目录；`PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`）。
> **生产 `:8080` / `~/.peekview/` / pipx 全程未触碰。** `[PROD_NOT_TOUCHED]`

### 1.1 A1–A13 逐条复核

| # | P0 断言 | 复核结论 | 证据 |
|---|---|---|---|
| A1 | `decode_access_token` 无 `aud`/`iss`/`typ` | **成立** | `auth.py:112-118` payload 仅 `sub`/`exp`/`iat`；`auth.py:132` `jwt.decode(token, key, algorithms=['HS256'])` 无 audience/issuer 参数 |
| A2 | cookie 分支无类型判别 | **成立** | `auth.py:158-161` 任意 cookie 值直接赋给 `jwt_token`，**不过** `_looks_like_jwt` |
| A3 | 验证失败一律 `return None` | **成立** | `auth.py:188` 单一出口 |
| A4 | `pv_` 验证后等同完整 `User` | **成立** | `auth.py:182-186` `verify_api_key` 返回 `(user, _api_key_obj)`，`user` 直接 `return`，key 对象被丢弃 |
| A5 | `ApiKey` 无 scope / 用途 / audience | **成立** | `models.py:267-308` 九个字段全为标识与时间；docstring 明写 "permissions equivalent to JWT" |
| A6 | 无 OAuth 表 | **字面成立**，但推论"无 Grant 类基础"**不成立**（见 §2.6） | `models.py` 无 OAuth 类；`oauth` 三处 src grep = 0 |
| A7 | `scope` 概念不存在 | **成立** | `auth.py` / `_shared.py` 计数 **0 / 0**；全仓 13 处 `scope` 全部是 slowapi 限流参数（`@limiter.shared_limit(..., scope="entries_write")`）或英文注释 |
| A8 | HS256 密钥与会话 JWT 共用 | **成立** | `auth.py:26-28` 单一 `SECRET_KEY_FILE`；`create`/`decode` 同一 key，无 `kid`、无轮换入口 |
| A9 | `/login` 在 `FRONTEND_ROUTES` 但前端无该路由 | **成立** | `main.py:25` frozenset 含 `"login"`；`router.ts` 全文 11 条路由无 `/login` |
| A10 | `.well-known` 落 catch-all，按 Accept 分裂 | **成立** | `main.py:599-624`；`main.py:611` `if not _is_frontend_route(path) and _prefers_json(accept): return await resolve_entry_raw(request, path)`；`_prefers_json`(`main.py:28-50`) 需 json 可接受且 html 不可接受 |
| A11 | MCP 无 stdio 传输 | **成立** | `grep StdioServerTransport` src 零命中；4 处 `stdio` 全在 `cli/service.ts:595/602/609/692`（`spawn` 子进程参数）。传输仅 `StreamableHTTPServerTransport`（`server.ts:198`） |
| A12 | token 原样转发 | **成立但数量更正**：**2 处**（`client.ts:39`、`client.ts:136`）；`server.ts:190` 把 `auth.userToken` 存入 session 上下文，同源 | 见 D-b |
| A13 | 前端无「已授权应用」视图 | **成立** | `SettingsView.vue:72` `validTabs = ['profile','security','apikeys','user-manager']`；`router.ts` 无相关路由 |

### 1.2 3.3 两张实测表重跑 — 结论与 P0 完全一致

**表一（`.well-known` 按 Accept 分裂）**：

| 路径 | `Accept: */*` | `Accept: application/json` |
|---|---|---|
| `/.well-known/oauth-protected-resource` | `200 text/html`（index.html） | `404 application/json` `{"error":{"code":"NOT_FOUND","message":"Entry not found: .well-known/o...` |
| `/.well-known/oauth-authorization-server` | `200 text/html` | `404` 同上 |
| `/.well-known/jwks.json` | `200 text/html` | `404` 同上 |
| `/.well-known/anything-at-all` | `200 text/html` | `404` 同上 |
| `/api/v1/definitely-not-a-route` | `404 application/json` `{"detail":"Not found"}` | 同左 |

**表二（无效凭证）**：

| 端点 | 无凭证 | 有效 JWT | 过期 JWT | 错签名 | 垃圾串 |
|---|---|---|---|---|---|
| `GET /api/v1/auth/me` | 401 | **200** | 401 | 401 | 401 |
| `GET /api/v1/apikeys` | 401 | **200** | 401 | 401 | 401 |
| `GET /api/v1/entries`（公开列表） | **200** | **200** | **200** | **200** | **200** |

**表三（私有 entry 矩阵，`/entries/{slug}` + `/download` + `/raw` 三端点行为一致）**：

| 凭证 | 结果 |
|---|---|
| 无凭证 | 404 |
| 有效 JWT | 200 |
| 过期 JWT | 404 |
| 垃圾串 | 404 |
| 有效 `pv_` | 200 |
| 伪造 `pv_` | 404 |

→ **C8 的口径由此确定**：`require_auth` 端点确实正确返 401；不可区分只发生在**允许匿名访问**的端点上；私有资源返 404 是**有意的防枚举设计**（`entry_service.py:89-104` docstring 明写 N8），不得为"可区分"改成 403。

**表四（48 格状态码矩阵 = 4 凭证态 × 3 资源 × 4 路径）**——这是 BDD-2 的**判定基准**（此前 BDD-2 引用的"48 格矩阵"在正文缺失，本次补齐）。

复跑命令（受 git 跟踪的探针，见 §1.6）：
`python3 scripts/probe-runtime-baseline.py --json .agate-tmp/probe-baseline/out.json`

**观测配置（矩阵结论只在该配置下成立，必须随结果一同引用）**：
`PEEKVIEW_DEBUG_MODE=1`、`PEEKVIEW_SERVER__API_KEY` **未设**、`PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0`（关限流：48 格会在同一分钟内发 >60 次写请求，撞 429 后与"权限拒绝"不可区分）、`PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`。

资源见图例；team entry 由用户 B 建 team、用户 A 作为**非 owner 成员**（这样"成员可见但非 owner"才可观测）。

| 资源 | 凭证态 | read | write | download | delete |
|---|---|---|---|---|---|
| **公开**（owner=A，`is_public=true`） | 无凭证 | 200 | 404 | 200 | **200 ※** |
| | 有效 JWT（A） | 200 | 200 | 200 | 200 |
| | 过期 JWT | 200 | 404 | 200 | **200 ※** |
| | 错签名 JWT | 200 | 404 | 200 | **200 ※** |
| **私有**（owner=A，`is_public=false`） | 无凭证 | 404 | 404 | 404 | **200 ※** |
| | 有效 JWT（A） | 200 | 200 | 200 | 200 |
| | 过期 JWT | 404 | 404 | 404 | **200 ※** |
| | 错签名 JWT | 404 | 404 | 404 | **200 ※** |
| **team**（owner=B，A 为非 owner 成员） | 无凭证 | 404 | 404 | 404 | **200 ※** |
| | 有效 JWT（A） | 200 | **404 〔BASELINE_CHANGE〕** | 200 | **404 〔BASELINE_CHANGE〕** |
| | 过期 JWT | 404 | 404 | 404 | **200 ※** |
| | 错签名 JWT | 404 | 404 | 404 | **200 ※** |

> **[BASELINE_CHANGE: 2026-11-29，主 Agent 批准] team × 有效 JWT(A) × write：200 → 404；× delete：200 → 404**
>
> P2 阶段 architect 在复核 L4 形态时发现本行两格与实测不符，主 Agent **亲自隔离实跑独立确认**（两轮，第二轮专为 delete 格）：B 建 team、A 为非 owner 成员（DB 核实 `entries.owner_id=B`、`team_members` 含 A）、B 建 team entry，A 用有效 JWT 访问同一 entry 的四条路径，实测 **READ 200 / DOWNLOAD 200 / WRITE 404 / DELETE 404**。
>
> **delete 格的 404 已排除 `allow_local` 旁路干扰**：该旁路条件是 `current_user is None`（未解析出用户），而本格用的是**有效 JWT**，是已认证用户 ⇒ 不走旁路 ⇒ **纯 L4 授权判定**，不受下方 ※ 注覆盖。即：delete 列中「无凭证 / 过期 / 错签名」三行的 200 是旁路（按 ※ 注解释），而「有效 JWT」行的 404 是真实授权结论。
>
> **为何改期望值而非改代码**（三条依据，非"迁就现状"）：
> 1. **可见性谓词不授予处置权**是全仓既有统一原则，不止 team 一例：同一实测中，非 owner 对**他人公开 entry** 的 write/delete 也是 **404**（READ/DOWNLOAD 200）。若把 team 成员写/删改成 200，将使 team 成为唯一"可见即可改"的例外。
> 2. **语义自洽**：「团队可见 = 只读」是当前实现的真实语义；本任务目标是**统一并显式化**判定关系，不是改变团队协作语义（后者属产品决策，不在 P0 §5.1 的 W1–W6 范围内）。
> 3. **不构成对既有行为的放宽**：改期望值是把基线写对，不改变任何运行时行为。
>
> **对 BDD 的影响**：BDD-2 的 Given/When/Then **语义未变**（仍是"每格与表四逐格一致，差异 0 格"），仅基准表中该行的两格数值被更正。BDD-2 的「必含子判据」三条（无凭证读公开 200 / 读私有 404 / 读 team 404）不受影响。
>
> **一处自我更正记录**：第一轮修正时 main Agent 只改了 write 格、漏了 delete 格——尽管**当轮自己的实测输出里已写明 `DELETE -> 404`**。该遗漏由 P2 architect 在定稿复核中指出（并给出"owner 事后复读 200 证明 entry 仍在"的排除性证据）。教训：把实测结论转抄进基线表时，必须**逐格对照实测输出核对**，不能只改"最先想到的那一格"。
>
> **写入方式说明**：本条属 P1 基线变更，按 P1 卡「P1 基线保护」须经主 Agent 显式批准并标注——已批准，标注如上。

**※ 关于 delete 列的 200（必须按旁路解释，不得当作权限判定结果）**：`server.api_key` 为空时，`api/entries.py:477` 计算 `allow_local = no_server_auth and current_user is None`，`delete` 路由因此对**任何**未解析出用户的请求走 `allow_local` 分支（`entry_service.delete_entry` 首行 `if allow_local: return self.delete_entry_by_api_key(slug)`，**完全跳过 owner 检查**）。实测确认：无凭证 / 过期 JWT / 错签名 JWT 三种情况下 `DELETE /api/v1/entries/{slug}` 均返回 **200，且资源真的被删除**（owner 随后重读得 404）。

→ 这是**本任务必须显式处理的既有安全面**，不是观测噪声：(a) 矩阵中 delete 列**只有"有效 JWT"那一行反映真实授权判定**，其余三行反映的是 local 模式旁路；(b) 该旁路仅在**未配置 master key** 的部署上出现，配置了 `PEEKVIEW_SERVER__API_KEY` 的部署不会走到它——因此 delete 列**必须在"未设/已设 master key"两种配置下分别复核**（与 BDD-16/17/18 的配置前提同源，见 §12 U9）；(c) 它是否属于须修复的缺陷，交由 S1 裁决并落成 BDD（见 §7 Q15），P1 只如实登记现状。

**矩阵读法（口径统一，修正评审指出的"4×3×4 与 3 端点×6 凭证口径打架"）**：本表按「资源 × 凭证态 × 操作路径」组织（4×3×4=48 格）；§1.2 表三按「私有 entry × 6 种凭证 × 3 个端点」组织（18 格）。两者**不是同一张表的不同写法**——表三穷举凭证种类（含 `pv_` 两态），表四穷举操作路径（含写/删，表三没有）。BDD-2 以**表四**为判定基准；表三保留为"私有资源 × 凭证种类"的补充观测。

### 1.3 3.4 `pv_` 全权实证 — 完全复现

隔离环境实跑序列：

```
admin1 提升 is_admin=1 -> login 200 -> POST /api/v1/apikeys 201 (pv_T-suABk...)
GET    /api/v1/admin/stats                (Bearer pv_...) -> 200
GET    /api/v1/admin/users                (Bearer pv_...) -> 200
DELETE /api/v1/admin/users/3              (Bearer pv_...) -> 204
bob 是否仍存在？ count = 0    ← 用户被实际删除
对照：GET /api/v1/admin/stats (Bearer JWT) -> 200   ← pv_ 与 JWT 权限等价性成立
```

**但越权面须精确界定**（P0 未区分，本轮补测）：`pv_` 的越权是**"以持有者身份执行全部操作"**，不是"跨用户操作"。实测：

| 用例 | 结果 |
|---|---|
| bob 用**自己的** `pv_` 删 alice 的私有 entry | **404**（被 L4 挡住） |
| bob 用 JWT 删 alice 的私有 entry | **404** |
| alice 用**自己的** `pv_` 删自己的 entry | **200** |

→ 真正的风险是「**管理员把 `pv_` 交给脚本后，脚本等价于管理员账号密码**」，而非任意用户互相越权。这条区分直接影响 C10/D5 的判据写法。

### 1.4 测试与工具链基线（实测）

| 端 | 命令 | 结果 |
|---|---|---|
| 后端 collect | `pytest backend/tests --collect-only -q` | **1226 tests** |
| 后端认证子集 | `pytest test_auth test_apikey test_admin_perm test_security test_t082_dedup test_share_security` | **140 passed, 1 skipped, 0 failed**（exit 0） |
| 前端单测 | `npx vitest run`（frontend-v3） | **128 files / 1531 passed, 4 skipped（1535）**（exit 0） |
| MCP 单测 | `npm test`（packages/mcp-server） | **18 files / 278 passed**（0 failed） |
| E2E 基建 | `frontend-v3/e2e/` | **46 个 spec**；`playwright.config.ts` 2 project（Desktop Chrome / Pixel 5）；**刻意不配 webServer**，依赖运行中的 `:8888`（`BASE_URL` 注入） |
| 工具链 | ruff / vue-tsc / vitest / node / pytest | **0.15.22** / **2.2.12** / **1.6.1** / **v24.22.3** / **9.1.1** |

→ `project.md:28` 的基线数值两处已漂移（1068→1226、1215→1531）。E2E 目录内**无任何 auth/oauth 类 spec**（最接近的是 `t079-auth-consistency.spec.ts`）→ **U6 部分成立**：基建存在，但认证域无既有覆盖可复用。

### 1.5 U11 / U8 / U1 — P0 未取得的数据，本轮补齐

| 编号 | P0 状态 | 本轮实测结果 |
|---|---|---|
| **U1** disable 链路 | 未实跑 | **成立**。alice disable 后：旧 JWT → `/auth/me` **401**；`pv_` → **401**；重新登录 → **401**。三条全部立即生效，无缓存延迟 |
| **U8** API Key 撤销延迟 | 未取得数据 | **已取得**。撤销前 200 → `DELETE /apikeys/{id}` 200（4.2 ms）→ 撤销后立即 `/auth/me` **401**（往返 2.4 ms）。**SQLite 单进程下撤销立即生效，无可测延迟** |
| **U11** 登出/改密对已签发 JWT 的影响 | 未实测 | **新发现（反向）**：登出后旧 JWT 访问 `/auth/me` 仍 **200**（`POST /auth/logout` 仅 `delete_cookie`，`api/auth.py:186-188`）；改密后旧 JWT 仍 **200**（`api/auth.py:254` 只改 `password_hash`，不吊销 Token）。→ **现有系统唯一能"使已签发凭证失效"的路径是 disable 用户** |

**U8 补注**：以上为单实例 SQLite 事实。多实例 / 多进程部署下的凭证传播**未验证**（本任务范围内不假设）。

### 1.6 可复跑基线探针（入库路径）

**脚本路径：`scripts/probe-runtime-baseline.py`（受 git 跟踪）**。P1 首轮把探针放在 `.agate-tmp/p1-s0/probe.py`，而 `.agate-tmp/` 被 `.gitignore:105` 忽略、`git ls-files` 不含它——故"仓库内存在可复跑脚本"当时不成立。本轮改为入库路径，并实测该路径不触发既有门禁：

| 复核项 | 实测命令 | 结果 |
|---|---|---|
| 不被 `.gitignore` 忽略 | `git check-ignore -v scripts/probe-runtime-baseline.py` | exit 1（**未被忽略**，可入库） |
| 不被 pytest 收集 | `backend/pyproject.toml` `[tool.pytest.ini_options]`：`testpaths=["tests"]`、`python_files=["test_name"格式]` | `scripts/` 不在 testpaths；文件名不匹配 `test_*.py`/`*_test.py` ⇒ **不收集**，不抬高后端基线 |
| 不被 ruff lint 扫 | `Makefile:191` `lint` = `cd backend && .venv/bin/ruff check peekview/ tests/` | `scripts/` **不在扫描面** |
| 既有先例 | `scripts/audit-utc-semantics.py`（TPV0102，同为"一次性审计脚本、非 pytest 用例"） | 同一模式已有先例 |

脚本产出四组结果，且**区分"运行时可观测项"与"静态事实项"**（这正是首轮 BDD-1 的缺陷根源——它要求运行时探针产出静态直读结论）：

- **运行时可观测项**：58 个 API 操作数、`.well-known` 双 Accept 响应（未设/已设 master key 两种配置各一组）、三类撤销的生效时序（disable / API Key 撤销 / share 撤销）、**48 格状态码矩阵**。
- **静态事实项 A1–A13**：由脚本以「grep/正则/AST 断言 + 期望值」形式核验，输出 `PASS/FAIL` 逐条判定——**不是"运行探针生成结论"**。每条断言都写明 `expected` 与 `actual` 两个值，判据可复核。

**实测结果（本轮跑通，exit 0）**：A1–A13 共 **19 条断言全部 PASS**；58 API 操作数 = **58**；48 格矩阵实测 **48 格**；`.well-known` 双配置差异见下表。

**新一轮实测发现（P1 首轮未记录，须进 BDD 判据）——`PEEKVIEW_SERVER__API_KEY` 对 `.well-known` 的影响**：

| 配置 | `Accept: */*` | `Accept: application/json` |
|---|---|---|
| `PEEKVIEW_SERVER__API_KEY` **未设**（表一现状） | `200 text/html` | `404` `NOT_FOUND` / `Entry not found` |
| `PEEKVIEW_SERVER__API_KEY` **已设** | **`401`** `UNAUTHORIZED` / `Invalid or missing API key` | **`401`** 同上 |

根因：`main.py` 的全局 API key 中间件一旦配置 `server.api_key` 就启用，其放行面（`/health`、`/metrics`、`/assets`、`/`、`/api/v1/auth`、`/api/v1/apikeys`、`/{slug}/raw`、`pv_` 载体）**不含 `.well-known/*`** ⇒ 未携带 master key 的 `.well-known` 请求在**中间件层即被 401 拦截，根本到不了 catch-all**。

⇒ **BDD-16/17/18 必须声明验收配置**（否则环境选择直接决定 PASS/FAIL），见 §3.5 三条的"配置前提"。

---

## 2. 需求复述

### 2.1 一句话

在 PeekView 现有产品内，把「**身份（L1）— 凭证与授权关系（L2）— 用户资源权限（L3）— 资源访问决策（L4）**」四层关系定义清楚并可验证；让 OAuth 作为**可选能力**接入而不破坏现有部署；不改产品形态、不废弃 API Key、不引入中心服务。

### 2.2 根本问题（不是"凭证格式不统一"）

现状是 **L1 部分实现、L2 空白、L3 存在、L4 分散且只看 L3**。后果可测：

- 任何凭证只要验证出 `User`，就获得该 User 的**全部**权限（`auth.py:181-189`）→ 第三方接入只能"给一把全权钥匙"（§1.3 实证可删用户）
- 没有任何「这个凭证被授权做什么」的表达 → 无法做最小授权，也无法向用户展示"谁被授予了什么"
- L4 判断散落在至少 **4 个 service + 2 个 api 模块**，`can_read_entry` 只有 1 个消费点（见 §4.6）→ 新增凭证类型时无法保证一致性

### 2.3 交付四块（对应 W1–W6）

| 块 | 内容 | 对应领域 |
|---|---|---|
| **A. 现状与关系模型** | L1–L4 分层定义、User/Credential/Client/Grant/Scope/Resource 关系、不变量 I1–I3、58 API × 6 MCP 工具 × 风险对照表 | W1、W2 |
| **B. 统一认证与权限基础** | 凭证类型无歧义识别、无效凭证与匿名可区分（不破防枚举）、统一 L4 判定入口、API Key 权限模型 | W2 |
| **C. OAuth 可选能力 + MCP 集成** | AS 能力、授权确认页、Token 生命周期与撤销、已授权应用管理、MCP 四场景与 audience/scope | W3、W4、W5 |
| **D. 安全与交付** | 撤销传播、篡改拒绝、CSRF、兼容、迁移、文档、可复跑证据 | W6 |

### 2.4 已定决策（P1 不得推翻，也不得替 S1 展开）

| # | 决策 | P1 只做 |
|---|---|---|
| **D1** | AS「逻辑独立、部署内置」：代码边界独立 / 不新增进程端口容器 / 状态设计可分离 | 转成 3 条可判定 BDD（BDD-26、BDD-27、BDD-28） |
| **D4** | Scope 保留最小能力、粗粒度、**粒度须由 58 API × 6 工具 × 风险表推出**；API Key 保留兼容、本次不强制引入 Key Scope | 转成 BDD-29；**表所需原料已备齐（§5），但粒度划分交给 S1** |
| **8.3** | 三类权限不得混为一谈：`allow = UserPermission AND CredentialOrGrantLimit AND ResourcePolicy`；I1 交集非并集 / I2 缺省拒绝 / I3 L4 不被 L2 短路 | 转成 BDD-30（I1）、BDD-31（I2）、BDD-32（I3） |

### 2.5 明确不做（P0 5.2，P1 不改）

网站登录整体迁移 OAuth · 废弃 API Key · 官方中心认证平台 · 强制所有部署启用 OAuth · 强制所有 MCP 用 OAuth · 默认新增 STDIO MCP · 完整企业 IAM（SSO/MFA/社交登录/身份目录/完整 RBAC-ABAC）· 无必要地重构用户系统 · 无必要地更换技术栈 · 改造 Agateon · 顺带处理无关需求。

### 2.6 隐含需求

用户/P0 没说、但技术上必须做的。逐维度过。

#### 2.6.1 数据

- **已有存量必须不被破坏**：`users` 表 + `api_keys` 表 + `entry_shares` 表均在用。任何新增凭证关系不得要求现有 `pv_` key 重新签发（C26）。→ BDD-38
- **`EntryShare` 已经是 Grant 同构物，必须先裁决"复用还是新建"**（关键隐含需求）：
  `EntryShare`（`models.py:370-404`）= `entry_id`（资源范围）+ `expires_at`（有效期）+ `max_views`（用量上限）+ `created_by`（授予者）+ `revoked_at`（可撤销）+ 每次验证同步 `view_count`（有状态）。隔离实跑已验证其完整生命周期：`?share=` 200 → `revoke {share_ids:[1]}` 200 `{"revoked_count":1}` → 再访问 404。
  **如果 S1 另建一套 Grant 表而不处理它，仓库里将长期存在两套语义近似但互不认识的"授权-撤销"模型**——这正是"双端权限逻辑漂移"（R5）的第三种形态（同端内漂移）。→ S1 必须回答（§7 Q3），P1 只把它登记为隐含需求与 BDD-5 的判据覆盖面。
- **无 schema 变更也能达成 C1–C5**：关系模型与不变量可先以文档+测试形式落地（S1 定），但**一旦引入持久化 Grant，必须给出迁移与回滚**（C31）。→ §7 Q11 + C31（P8 交付文档清单），不单独设行为 BDD

#### 2.6.2 前端

- **需要一个新的用户可见页面（已授权应用管理）与一个新的授权确认页**（A9/A13）。这两页与既有 Settings tab、既有 `FRONTEND_ROUTES` 白名单**同时耦合**：
  `FRONTEND_ROUTES`（`main.py:25`）是**硬编码白名单**，`_is_frontend_route()` 只认白名单 + `users/` 前缀。新增前端路由**必须同步登记**，否则会掉进与 A10 同源的缺陷——`_prefers_json` 为真时被当作 slug 去查 entry。→ BDD-43
- **`/login` 是死配置**：`FRONTEND_ROUTES` 含 `"login"` 但 `router.ts` 无该路由（A9）。授权确认页不能照抄这个"先占白名单再补页面"的顺序，否则重犯同一错误。→ BDD-43 的第二判据
- **移动端布局是既有要求**：`SettingsView.vue` 有 `desktop-only` / `mobile-only` 双套（`:27-52`）。新 tab 若只做桌面端，移动端用户无法撤销授权（P10 落空）。→ BDD-41

#### 2.6.3 多端（MCP / CLI / API 必须同步）

- **MCP 侧判别逻辑是独立的第二套**：`server.ts:104` 只查 `pv_` 前缀，与后端 `auth.py:182` / `_shared.py:106/112` / `main.py:345+351` **四处各自为政**。新增第四类凭证若只改后端，MCP 会继续"只认 `pv_`"，形成 R5 漂移。→ BDD-33
- **MCP 的 token 透传形状是规范级违规，且与"做不做 OAuth"无关**：`client.ts:39/136` 两处把客户端 token 原样转发；MCP 规范（2026-07-28）明文 "The MCP server MUST NOT pass through the token it received from the MCP client."。引入 OAuth 后若不处理，新路径会复制同一形状。→ BDD-34
- **CLI 有独立的权限旁路**：`cli.py:710` `delete_entry(..., is_api_key_auth=True, allow_local=True)`；`entry_service.py:997` 该分支**完全跳过 owner 检查**（docstring 明写 "API Key holders can delete any entry"）。**实测该旁路只由 global master key 触发**（`api/entries.py:454` 传 `global_key_auth`），用户级 `pv_` 不触发。→ 属本次同类扫描范围（§4.8 回归面登记），不单独设 BDD

#### 2.6.4 边界

- **撤销必须"真生效"，但延迟允许按场景不同**：现有三条参照实现分别是 **disable 用户（立即）**、**撤销 `pv_`（立即，实测 2.4ms）**、**撤销 share（立即）**。OAuth 无状态 Token 是新增的第四类，D3 必须先裁决机制，C22 才可能给数值。→ BDD-20/21 写成**不依赖具体数值**的形式
- **`.well-known` 冲突面不止一条**：`GET /{path}`（SPA catch-all）与 `GET /{slug}/raw`（短链）都是 catch-all，注册在 `main.py:536/543` 与 `main.py:563` 的 `_setup_static_files` 之前。新增任何 `.well-known` 端点必须排在这两者之前。→ BDD-19

#### 2.6.5 兼容

- **不得为了"可区分"牺牲匿名与防枚举**（R3）：这是 P0 用整节 3.3 修正专门强调的约束。→ BDD-7、BDD-8
- **OAuth 关闭时全部现有行为不变**（C14/C29）：默认关闭，且关闭状态下不得有任何 OAuth 相关端点/中间件副作用。→ BDD-24
- **`pv_` 语义变更是破坏性变更**：若 S1 决定给 `pv_` 加 scope 或收窄权限，则现有脚本/CLI/外部集成会断裂。D4 已定"本次不强制引入 Key Scope"，故 P1 只允许"保留现状 + 显式记录风险"或"提供**可选**限权能力"，不得做成默认收窄。→ BDD-38

---

## 3. BDD 验收条件

> 编号 `#### BDD-NN:` 连续 1–45。每条单一 Given/When/Then，可二值判定（PASS/FAIL）。
> BDD-45 为修复轮追加（CSRF，BLOCKER-4），编号追加在末尾、**不重排 1–44**。
> 判据均以**可观测行为**表述，不绑定 CSS 类名/组件名/具体库/具体 scope 字符串。
> **反模式自检已过**：无主观形容词、无实现细节绑定、每条单一场景。

### 3.1 现状基线可复现（C1、C2、C32）

#### BDD-1: 现状基线探测脚本可复跑，且运行时项与静态事实项分别可核验
- Given 受 git 跟踪的探测脚本 `scripts/probe-runtime-baseline.py` 存在于仓库（隔离数据目录，不触生产；不匹配 pytest 收集模式）
- When 在干净环境执行该脚本
- Then 同时产出两类可二值判定的结果，且各自与 P1 正文逐项一致（差异 0 项）：
  - **运行时可观测项（脚本实跑产生）**：58 个 API 操作数、`.well-known` 双 Accept 响应（`PEEKVIEW_SERVER__API_KEY` 未设与已设**两种配置各一组**）、三类撤销（用户禁用 / API Key 撤销 / share 撤销）的生效时序
  - **静态事实项（脚本以 grep/正则/AST 断言核验，不是"运行探针生成结论"）**：A1–A13 逐条给出「期望值 / 实际值 / PASS 或 FAIL」，共 19 条断言全部 PASS
- **判定基准**：两类结果的期望值全部写在 P1 正文（运行时项 → §1.2 表一/表四、§1.3、§1.5；静态项 → §1.1 的 A1–A13 表）。任一格与正文不符 → FAIL
- **说明**：本条首轮把 A1–A13 写成"由运行时探针产出判定"——A1–A13 是**代码直读结论**（如「`decode_access_token` 只验签名与 exp」），运行时探针原理上产不出；本轮拆成"运行时/静态"两类正是修掉这一点。脚本路径从 `.agate-tmp/p1-s0/probe.py`（被 `.gitignore:105` 忽略）改为 `scripts/probe-runtime-baseline.py`（受跟踪，见 §1.6 的四项落地复核）

#### BDD-2: 公开/私有/team 资源 × 四凭证态 × 四路径的状态码矩阵可复现
- Given 隔离环境中存在 1 个公开 entry（owner=A）、1 个私有 entry（owner=A）、1 个 team entry（owner=B 且 A 是**非 owner 成员**），观测配置为 `PEEKVIEW_SERVER__API_KEY` 未设 且 限流关闭
- When 以「无凭证 / 有效 JWT(A) / 过期 JWT / 错签名 JWT」四种凭证态分别访问三者的 read / write / download / delete 四条路径
- Then 得到 **48 格**（4 凭证态 × 3 资源 × 4 路径）状态码矩阵，每格与 **§1.2 表四**逐格一致（差异 0 格）
- **判定基准**：**§1.2 表四**（48 格，逐格给出期望状态码）。正文中不存在其他可与本条混淆的矩阵口径——§1.2 表三是"私有资源 × 6 种凭证 × 3 端点"（18 格）的补充观测，不作为本条基准
- **必含子判据**：「无凭证读公开 entry」= 200、「无凭证读私有 entry」= 404、「无凭证读 team entry」= 404
- **delete 列的口径约束（不得当作权限判定结果）**：§1.2 表四 delete 列中「无凭证 / 过期 JWT / 错签名 JWT」三行的 200，来自 `server.api_key` 为空时的 `allow_local` 旁路（`api/entries.py:477`），**不是 L4 授权判定**。故本条的 delete 列须在「`PEEKVIEW_SERVER__API_KEY` 未设 / 已设」**两种配置下分别记录**，并在验收报告中标注每格属于"授权判定"还是"local 旁路"
- **说明**：本条首轮的 Then 引用"48 格文档矩阵"但正文只有 18 格（且不含写/删路径）→ 无判定基准。本轮在 §1.2 补齐表四（48 格，逐格实测值），并统一了两张表的口径关系

### 3.2 四层职责与关系模型（C3、C4、C5、C6）

#### BDD-3: 四层职责各自的验证位置被指名且可定位
- Given 关系模型文档已成文
- When 逐层核对 L1/L2/L3/L4 的"在哪一处代码/模块被决定"
- Then 四层各有且仅有一个被指名的验证位置；且 L2 与 L3 未被合并成同一个权限概念（文中不出现"权限 = is_admin + scope"式表述）

#### BDD-4: 用户/凭证/Client/Grant/Scope/Resource 六元关系无歧义
- Given 关系模型文档已成文
- When 对六类实体逐一提问「它由谁创建、归属谁、生命周期由谁终止、权限边界是什么」
- Then 六个问题各有唯一答案，且答案之间不冲突（不存在"某实体既属于用户又属于 Client 且归属规则未定义"）

#### BDD-5: 关系模型覆盖仓库中**全部**已存在的凭证与授权实体
- Given 关系模型文档已成文
- When 用该模型逐一映射仓库现有的凭证/授权类实体（登录会话 JWT、用户 API Key、全局 master key、entry share token）
- Then 四类实体全部能在模型中找到位置；**share token 不得被遗漏**（其已具备资源范围/有效期/用量上限/授予者/可撤销五项 Grant 特征，见 §2.6.1）

#### BDD-6: 跨资源使用被拒绝
- Given 存在签发给资源 A 的凭证与资源 B 的访问路径
- When 用签发给 A 的凭证访问 B
- Then 返回拒绝（非 2xx），且拒绝响应不泄露 B 是否存在（不因"B 存在"与"B 不存在"给出不同状态码或不同错误码）

### 3.3 无效凭证与匿名（C8、C9）

#### BDD-7: 需凭证路径上无效凭证给出可区分的认证失败信号
- Given 某端点在无凭证时返回 401 且在有有效凭证时成功
- When 以「格式合法但签名错误」「已过期」「格式非法」三类无效凭证分别请求该端点
- Then 三类全部返回 **401**（而非 200/403/404），且响应体中错误码字段可区分"认证失败"与其他失败类型

#### BDD-8: 在允许匿名访问的路径上不得因"可区分"而改变既有行为
- Given 某端点允许匿名访问（如公开 entry 列表、公开 entry 读取）
- When 以无凭证与以无效凭证分别请求
- Then 两者响应状态码**相同**（均为 200 或均为 404），且私有 entry 对非 owner 仍返回 **404 而非 403**（防 slug 枚举，`entry_service.py:89-104` N8 语义不变）

#### BDD-9: 无效 OAuth Token 不静默降级为匿名
- Given 某请求携带一个 OAuth Token，且该 Token 满足以下任一条件：签名无效 / 已过期 / `aud` 不匹配 / `iss` 不匹配
- When 该请求发往一个"需凭证才能成功"的路径
- Then 四类情形各自返回拒绝（401），**且没有一类被当作匿名请求继续处理并返回成功或公开资源内容**

#### BDD-10: 凭证类型判别失败时不降级
- Given 一个既不像会话凭证、也不像 API Key、也不像 OAuth Token 的字符串被放入任一凭证携带位置（含 Cookie 与三种 Header 位置）
- When 发起请求
- Then 该请求被当作**未认证**处理（不是"当作某类凭证强行验证"），且不产生 5xx

### 3.4 API Key 与现有登录兼容（C10、C11、C12）

#### BDD-11: API Key 全生命周期可用
- Given 一个已登录用户
- When 依次执行「创建 Key → 用该 Key 访问需认证端点 → 查看 Key 列表 → 撤销 Key → 再用该 Key 访问」
- Then 五步结果依次为「创建成功 → 200 → Key 出现在列表中且不含明文 → 撤销成功 → 401」

#### BDD-12: API Key 的权限边界被显式记录且被测试覆盖
- Given 关系模型文档已记录 API Key 当前权限等价的边界（等价于持有者身份的完整权限，含管理员）
- When 阅读该记录并核对测试
- Then 文档存在一条可判定的边界陈述，且存在覆盖该边界的自动化测试（管理员用自己 `pv_` key 访问管理端点 → 成功；同时有测试记录该行为是**已知且被接受的风险**而非缺陷）

#### BDD-13: 网站登录方式保留且行为不变
- Given 一个已注册用户
- When 依次执行「登录 → 访问 `/auth/me` → 登出 → 再访问 `/auth/me`」
- Then 结果依次为「200 + 下发会话凭证 → 200 → 204 → 401（浏览器不再携带 Cookie 后）」

#### BDD-14: 用户被禁用后不能继续以该用户身份访问
- Given 一个已登录用户持有一枚有效会话凭证与一枚有效 API Key
- When 管理员将该用户禁用，然后用两枚凭证分别访问需认证端点
- Then 两者均返回 **401**，且该用户重新登录被拒绝
- **防回归**：此为当前已满足行为（§1.5 U1 实测），本 BDD 是**回归护栏**，不得因改造而失效

#### BDD-15: 现有凭证的失效语义缺口被显式记录
- Given 关系模型文档已记录现状
- When 核对「登出」「改密码」两个动作对**已签发会话凭证**的效果
- Then 文档明确记录：两者当前**都不会**使已签发凭证失效（登出仅清 Cookie，改密仅换 hash）；且该记录被引用为 D3 撤销机制设计的输入

### 3.5 `.well-known` 与协议元数据（C19）

> **本节四条（BDD-16/17/18/19）的公共配置前提（W-10）**：实测证明 `.well-known/*` 的可观测性**取决于 `PEEKVIEW_SERVER__API_KEY` 是否设置**（§1.6 表）。未设时：`*/*`→200 text/html、`application/json`→404 Entry not found；已设时：**两种 Accept 都在中间件层被 401 拦截**，端点自身根本没被调用到。
> ⇒ 本节 BDD **必须在两种配置下分别验收**，判据按配置分开写。已设 master key 的部署上，"端点返回协议要求内容"的前提是**该端点先进入中间件的放行面**——这是 P2 必须显式设计的一项，不能默认沿用现状。

#### BDD-16: `.well-known` 端点返回协议要求的内容（`Accept: */*`）
- Given 实例已启用 OAuth（或协议元数据端点已注册），且分别在「`PEEKVIEW_SERVER__API_KEY` 未设」与「已设」两种配置下观测
- When 以 `Accept: */*` 请求各 `.well-known` 端点
- Then 两种配置下**均返回 2xx** 且 `Content-Type` 为 JSON 类型（不是 `text/html`），响应体可被 JSON 解析且含协议要求的必备字段
- **现状对照（本条实现前即 FAIL，且两种配置失败原因不同）**：未设 master key 时返回 `200 text/html`（被子误当 SPA 页面，Content-Type 判据 FAIL）；已设 master key 时返回 `401 UNAUTHORIZED`（中间件层拦截，2xx 判据 FAIL）
- **配置前提不可省略**：若只在未设 master key 的 debug 实例上验收，会恰好避开"已设 master key"这条真实部署分支而得到假阳性

#### BDD-17: `.well-known` 端点返回协议要求的内容（`Accept: application/json`）
- Given 同 BDD-16（同样在「`PEEKVIEW_SERVER__API_KEY` 未设」与「已设」两种配置下观测）
- When 以 `Accept: application/json` 请求同一组端点
- Then 与 BDD-16 **完全相同**的 2xx/JSON 结果；**不得出现 `404` 且错误文案为 "Entry not found"**；已设 master key 时同样**不得出现 401**
- **说明**：此条与 BDD-16 必须分列——§1.2 表一实测证明两种 Accept 当前响应不同（`200 text/html` vs `404 Entry not found`），只测一种会漏
- **现状对照**：未设 master key → `404 NOT_FOUND` / `Entry not found: .well-known/...`（FAIL）；已设 master key → `401`（FAIL，原因同 BDD-16）

#### BDD-18: 未知 `.well-known` 路径不得被当作 entry slug
- Given 请求一个不存在的 `.well-known` 子路径，且分别在「`PEEKVIEW_SERVER__API_KEY` 未设」与「已设」两种配置下观测
- When 以 `Accept: application/json` 与 `Accept: */*` 分别请求
- Then 两种 Accept 返回**相同的 404 语义**（协议规范的 not-found），且错误码/文案中不出现 "Entry not found"；已设 master key 时返回的 401 也**不得以 "Entry not found" 作为文案**
- **配置前提**：已设 master key 的部署上，本条的"相同语义"指两种 Accept 都返 401（而非一个 401 一个 404）——**两种 Accept 不得因配置差异而给出不同状态码**

#### BDD-19: 新增 `.well-known` 路由不被 SPA catch-all 吞掉
- Given 实例的前端静态产物已存在（`_setup_static_files` 生效）
- When 请求新增的 `.well-known` 端点
- Then 返回该端点自己的响应（非 `index.html` 内容的 `text/html`）
- **判据可执行性**：`GET /{path}` 与 `GET /{slug}/raw` 两个 catch-all 均注册在 `main.py:563` 之前，故新路由必须同样前置；本 BDD 在实现前即 FAIL

### 3.6 撤销语义（C13、C21、C22、C23）

#### BDD-20: 每类撤销都有可验证的生效保证（不依赖具体延迟数值）
- Given 以下四类撤销各自可被触发：API Key 撤销 / OAuth Grant 撤销 / 用户禁用 / Client 禁用
- When 对每一类执行撤销，然后立即用被撤销的凭证访问受保护资源
- Then 四类全部返回拒绝（401/403），**没有任何一类仍返回 2xx**
- **不写具体毫秒数**：数值须 D3 裁决后由 P2 定；本条只要求"立即（同一请求序列内）即拒绝"这一可二值判定的性质

#### BDD-21: 撤销延迟的测量方法与实测值被报告
- Given P5/P6 阶段存在一个可执行的撤销延迟测量脚本
- When 对 BDD-20 的四类撤销各跑该脚本
- Then 报告给出每类的「测量方法（含测量点定义）」+「实测值」+「测量环境（实例数/存储后端）」；报告存在且四项字段齐全即 PASS，**数值本身不设阈值**（阈值待 D3 裁决）

#### BDD-22: 撤销不改变「不依赖该 Grant 的放行」，且不留下「撤销后反而放行」的格
- Given 准备一组固定的受保护请求集合 S，其中**显式包含**「用该 Grant 自身的凭证发起的请求」与「用其他凭证（用户 API Key / 会话凭证 / 另一未撤销的 Grant）发起的、覆盖原 Grant 范围内同一资源的请求」
- When 先把该 Grant 置于**生效**状态，对 S 逐条执行并记录每个请求的放行结果；再**撤销**该 Grant，对同一 S 逐条重放并记录结果
- Then 对 S 中的每个请求，只允许出现以下三种前后差分，且**差分表逐格二值判定**：
  - `生效=放行 → 撤销=拒绝`：该请求的放行依赖该 Grant（含"用该 Grant 自身凭证"的请求）→ **PASS**
  - `生效=放行 → 撤销=放行`：该请求不依赖该 Grant（由其他凭证自身的授权范围放行）→ **PASS**
  - `生效=拒绝 → 撤销=拒绝`：该 Grant 与本请求无关 → **PASS**
  - 第四种差分 `生效=拒绝 → 撤销=放行`：撤销**反而**使原本被拒的请求放行 → **FAIL**（这是"残留放行"的唯一可观测形态）
- **判据（单出口）**：整张差分表中 `生效=拒绝 → 撤销=放行` 的格数为 **0**；且「用该 Grant 自身凭证」的请求必须落在第一种差分（撤销后必须被拒）
- **说明（W-4 修法选择）**：本条首轮 Then 首句允许"其他凭证成功"、末句又要求"其他凭证不得成功"，对同一 Given 可推出相反预期（双出口不自洽），且引入了一个未定义的"Grant 专属操作"。本轮改为**单出口差分形式**——不再预测"其他凭证该不该成功"（那取决于该凭证自身授权范围，P1 不该替它拍板），而只断言"撤销只能收紧、不能放宽"这一必然性质。差分形式同时覆盖了原两句话的意图，无需定义"Grant 专属操作"。
- **未拆成 BDD-22a/22b 的理由**：拆号会使 BDD 标题数变成 46，与本次门槛固定的 45 冲突；dispatch 明确允许"等价地改写为单出口可判定形式"这一分支，故取此分支。若 P2 认为需要按凭证类型细分，可在 P2 拆为 22a/22b（WARNING-9 已建议凡多变体在 P2 前拆号）

#### BDD-23: 错误 Audience / Issuer / Scope 全部被拒
- Given 一枚结构合法但被篡改的 OAuth Token
- When 分别构造「`aud` 指向其他资源」「`iss` 指向其他签发者」「`scope` 超出 Grant 记录范围」「`scope` 为空/缺失」四种变体并请求受保护资源
- Then 四种变体**全部返回拒绝**（401/403），且**「`scope` 为空/缺失」不得被当作"无限 scope"而放行**（这是 I2 的直接判据）

### 3.7 OAuth 可选性与部署形态（C14、C15、D1）

#### BDD-24: OAuth 关闭时现有功能完整可用且无副作用
- Given 一个 OAuth 未启用的实例
- When 执行现有功能全集（登录、发布、读取公开/私有 entry、下载、分享、star、team 操作、API Key 全生命周期）
- Then 全部成功，且**不出现任何 OAuth 相关端点被注册、任何 OAuth 相关中间件被执行、任何 OAuth 相关数据表被要求存在**（以路由表与启动日志为证据）

#### BDD-25: OAuth 启用不引入外部依赖
- Given 一个 OAuth 已启用的实例，运行在**无公网访问**的隔离网络
- When 执行完整授权流程（Client 注册/发现 → 用户授权 → Token 签发 → 带 Token 访问受保护资源 → 撤销）
- Then 全流程成功；过程中**没有任何请求发往本实例之外的地址**（以网络日志/拦截代理为证据）

#### BDD-26: AS 代码边界独立（D1 含义 1）
- Given AS 能力已实现
- When 检查代码组织
- Then AS 相关实现不与 `get_current_user` / 会话 JWT 逻辑位于同一文件；`auth.py` 内不出现 AS 路由或 Grant 持久化逻辑

#### BDD-27: AS 不新增部署单元（D1 含义 2）
- Given OAuth 已启用
- When 启动实例并统计监听端口、进程数与容器数
- Then 与 OAuth 未启用时**完全相同**（不新增端口、不新增进程、不新增容器，仍由现有 app 工厂装配、现有进程承载）

#### BDD-28: AS 状态表与用户表之间不存在级联删除依赖（D1 含义 3 的可测形式）
- Given AS 的状态表（client / grant / token）已持久化，且实例已完成数据库迁移
- When 对 AS 的每张状态表执行 `PRAGMA foreign_key_list(<as_table>)`，并额外做一次实删观测：在 `users` 表删除一行后，检查该用户在 AS 状态表中对应行是否仍存在
- Then 两条断言同时成立：
  - **外层断言**：AS 状态表指向 `users` 的外键中，`on_delete` 均**不等于 `CASCADE`**（`NO ACTION` / `RESTRICT` / `SET NULL` 均可）
  - **实删断言**：删除 `users` 表中某用户行后，AS 状态表中该用户的 client/grant/token 行**仍然存在**（未被级联删除），且应用层对该用户的后续请求给出**明确错误**（非静默丢失、非 5xx）
- **判定命令（写死到可执行程度）**：`sqlite3 <db> "PRAGMA foreign_key_list(<as_table>);"`，逐行读第 7 列（`on_delete`），任一行等于 `CASCADE` → **FAIL**
- **现状对照（可参考基线）**：现有 `entry_shares` 表对 `users` 的两条外键 `on_delete` 均为 **`NO ACTION`**（`created_by → users.id`、`entry_id → entries.id`），符合本条期望形态；而 `entries.owner_id → users.id` 与 `team_members.user_id → users.id` 为 `CASCADE`——**本条只约束 AS 新增的 client/grant/token 三表，不回溯要求改造既有表**
- **说明**：本条首轮的 Then 是「不存在只有同库才能成立的强耦合语义（例如不依赖跨表外键级联）」——这是**无探测范围的全称否定断言**（外键只是一例，枚举无法闭合），且 When 是"审查文档"、Then 是文档结论而非可观测行为。本轮改为上述两条可机械断言的判据，探测范围明确限定为"AS 状态表 → users 的外键 + 一次实删观测"
- **"未来可拆库"的设计边界说明**：作为设计文档要求在 P2 声明（本 BDD 不负责验收文档措辞，只验收上两条机械判据）

### 3.8 Scope 最小化与三类权限合取（C16、D4、8.3）

#### BDD-29: Scope 类别数由「API × 工具 × 风险」对照表推出，且不做先验预设
- Given 存在一张覆盖全部 58 个 API 操作与 6 个 MCP 工具的对照表
- When 核对 Scope 类别定义
- Then ①对照表存在且 58+6 行齐全；②每个 Scope 类别在表中有明确对应的操作集合；③**类别数量不多于表中"操作风险同质组"的数量**（即没有为单一操作单独造一个 scope）；④不出现未经该表推导的预设细粒度 scope

#### BDD-30: Scope 不扩大用户自身资源权限（I1 交集非并集）
- Given 用户 A 对资源 R 无写权限，但其持有的 Grant 含写 scope
- When A 以该 Grant 尝试写 R
- Then 返回拒绝（403 或 404）
- **反例对照（必须同时验证）**：同一 Grant 对 A **有**权限的资源 R' 写操作返回成功 → 证明拒绝原因是 I1 而非 scope 整体失效

#### BDD-31: 缺省拒绝（I2：无 scope 信息 ≠ 无限 scope）
- Given 一个凭证/Grant 的授权范围信息缺失、为空或无法解析
- When 用它访问任一受保护资源
- Then 返回拒绝；**不得放行**
- **反例对照**：同一资源用范围信息完整的凭证访问返回成功 → 证明拒绝原因是 I2 而非资源不可达

#### BDD-32: L4 不被 L2 短路（I3）
- Given 一个既有 read scope 又是管理员的用户，访问一个按资源规则要求"team 成员"的资源
- When 发起访问
- Then 仍按资源规则判定（非 team 成员 → 拒绝）；**"是管理员"与"有 read scope"两者相加不得替代资源规则**
- **⚠️ 本条与现状冲突，是正确的新增要求，P2 必须显式处理**：现实现 `can_read_entry` 首行是 `if entry.is_public or is_admin: return True`（`entry_service.py:97`）——**admin 直接短路 L4**。故 P0 §8.3 的 I3（"L4 不被 L2 短路"）与"现有 admin 短路 L4"是两个不同约束，本条要求前者成立。**P2 必须定义 admin（L3 的最高位）在 I1–I3 合取模型中的位置**，否则本条与现有 admin 语义直接冲突——见 §7 Q16

### 3.9 MCP 集成（C17、C18、C6、C20）

#### BDD-33: MCP 侧与后端使用同一套凭证判别口径
- Given 存在 N 类凭证（N ≥ 3）
- When 逐类检查其在「后端入口」与「MCP Server 入口」的识别结果
- Then N 类在两侧的识别结果**逐类一致**；不存在「后端认识但 MCP 一律拒绝」或反之的情形（当前 `server.ts:104` 只认 `pv_` 前缀，本条在实现前即 FAIL）
- **[BASELINE_CHANGE: 2026-11-30，主 Agent 批准] 排除 `SESSION_JWT` 于「逐类一致」的适用范围**
  实现刻意为 MCP 收窄：`server.ts` 对 `Bearer` 中的 `SESSION_JWT` 显式返回
  `401 Session JWT is not accepted; use OAuth access token or API Key`，而后端仍接受会话 JWT。
  理由：MCP Server 是**独立进程/独立信任域**，会话 JWT 是浏览器侧凭据，把它交给 MCP 等于把
  浏览器会话搬到第三方进程，且 P2 只承诺 MCP 接受 `pv_` + `at_` 两类。该收窄是**更严**而非更松，
  故不违反本条的安全意图；「逐类一致」改为在 **`pv_` / `at_` / 无效凭证** 三类上校验（这三类两侧一致）。
  证据：`packages/mcp-server/src/server.ts:127-129`、`packages/mcp-server/tests/tpv0107_oauth.test.ts`。

#### BDD-34: MCP Server 不把客户端凭证原样转发给下游
- Given MCP Server 收到一个客户端凭证
- When 它代客户端访问 PeekView API
- Then 发往 PeekView API 的凭证**不是客户端原始凭证**（以出站请求头为证据）；且下游仍能正确识别最终用户身份
- **说明**：当前 `client.ts:39` 与 `client.ts:136` 两处均为原样转发，本条实现前即 FAIL

#### BDD-35: MCP 不能绕过后端资源权限控制
- Given 一个 MCP 客户端请求访问某资源，而后端资源规则判定为拒绝
- When 该请求经 MCP Server 转发
- Then 最终对该 MCP 客户端返回拒绝，且**拒绝语义与后端直接返回时一致**（不被 MCP 层改写为成功或改写为不同错误类别）

#### BDD-36: Streamable HTTP MCP 可通过 OAuth 流程端到端访问
- Given OAuth 已启用、MCP Server 已配置为使用该实例
- When 执行「MCP Client 发起授权 → 用户确认 → MCP Server 获得可用的访问凭证 → 调用 MCP 工具 → 拿到真实数据」
- Then 全链路成功，且**为端到端实跑证据**（真实 HTTP 往返 + 真实工具调用结果），不是 mock 声明

#### BDD-37: STDIO 不被作为验收条件
- Given MCP Server 当前只有 Streamable HTTP 传输
- When 核对本次交付的验收范围
- Then 验收条目中不含任何 STDIO 相关要求；若引入 STDIO，须有独立批准的产品需求作为前置（本条为**约束型 BDD**：验收清单中不出现 STDIO 条目即 PASS）

### 3.10 兼容性（C26、C27、C28）

#### BDD-38: 现有 API Key 客户端不受影响
- Given 一组使用 `pv_` key 的现有客户端调用方式（`Authorization: Bearer pv_...` 与 `X-API-Key: pv_...` 两种载体）
- When 在改造后的实例上执行兼容性清单
- Then 两种载体全部成功，且**无需重新签发任何 Key**（不要求用户迁移数据）

#### BDD-39: 读、写、删除、下载四类路径各有允许与拒绝双向用例
- Given 四类路径（读 / 写 / 删除 / 文件下载）各有至少一个"应允许"与一个"应拒绝"场景
- When 逐一执行
- Then 八格结果全部符合预期（4 允许 + 4 拒绝）；不存在"只验了只读"的缺口

### 3.11 前端管理与体验（C13、P10、P11、A13、A9）

#### BDD-40: 交互行为：已授权应用列表可见且可撤销
- Given 用户 A 已通过授权流程授予 2 个应用访问权
- When A 打开设置页的「已授权应用」区域
- Then 页面列出 **2** 条记录，每条含「应用标识、授权范围、授权时间」三项；对其中 1 条执行撤销后，列表变为 **1** 条，且被撤销应用用原授权访问时被拒绝

#### BDD-41: 布局结构：新增区域在桌面与移动两种布局下均可到达且可操作
- Given 同一用户分别在桌面视口（宽度 ≥ 1024px）与移动视口（宽度 ≤ 480px）打开设置页
- When 定位「已授权应用」区域并执行一次撤销
- Then 两种视口下该区域**均可见、均在无需横向滚动的情况下完成撤销操作**；且两种视口下撤销结果一致（列表条数 -1）

#### BDD-42: 授权确认页存在且拒绝即不授权
- Given 一个 Client 发起授权请求，用户已登录
- When 用户①在确认页选择拒绝，②再次发起并选择同意
- Then ①返回拒绝语义且**不产生任何 Grant 记录、不签发任何 Token**；②产生 Grant 记录并签发 Token
- **说明**：当前前端无独立登录页（A9，`/login` 在 `FRONTEND_ROUTES` 但无路由），确认页须作为新路由建立并同步登记白名单

#### BDD-43: 新前端路由不落进 entry slug 解析分支
- Given 新增的授权确认页与已授权应用页路由已注册
- When 以 `Accept: application/json` 与 `Accept: */*` 分别访问这两个路由
- Then 两种 Accept 均返回 SPA 页面（`text/html` / 或该路由自身语义），**均不被当作 entry slug 查询**，不出现 "Entry not found"
- **说明**：这是 BDD-18/19 在前端侧的对应判据；根因是 `FRONTEND_ROUTES` 硬编码白名单未登记新路由

### 3.12 人工体验路径（强制节：seed → 页面有内容）

#### BDD-44: 人工体验：按文档 seed 后「已授权应用」页面有内容
- Given 开发者**按项目文档执行 seed 流程**（`make debug-seed` 灌入 `scripts/seed-data/` 的用户 `alice/bob/carol`、密码 `testpass123` 与 18 个 entry，**并按同一份文档执行其中记载的授权步骤**，在隔离实例上用 alice 授予任一 Client 一次授权），且该「授权步骤」已作为交付文档的一部分写明（见下方"文档交付物"）
- When 人工以 alice 登录，在浏览器打开「设置 → 已授权应用」
- Then 页面渲染出**至少 1 条**授权记录（可见应用标识与授权范围文本，非"暂无数据"空态）；且该记录可通过点击撤销按钮移除
- **不可替代性**：本条不得用 fixture/单测断言替代——它验证的是"按文档操作后人工在浏览器里确实看得到内容"
- **文档交付物（本条的前置，属 P8 文档清单 C31 的一项）**：文档中的 seed 章节必须包含"如何产生至少 1 条可见的授权记录"这一步（生成方式不限），使「按文档执行」得到非空态
- **说明（W-5 修法选择）**：实测 `scripts/seed-debug.py` 只建 users/entries，**不产生任何 grant**（`grep -nE "oauth|grant|授权" scripts/seed-debug.py` = 0 命中）→ 单跑 `make debug-seed` 后「已授权应用」页面是**空态**，与强制句式「Given seed 数据 → 页面有内容」的本意不符。本轮取 dispatch 给出的**方式②**：Given 明确写成「按文档执行 seed **并完成文档记载的授权步骤**」，同时把该文档步骤登记为本条的前置交付物。**不取方式①（改 seed 脚本让它直接造 grant）**：那会让 seed 依赖 OAuth 已实现，而 OAuth 是本任务要新建的能力——seed 脚本在当前仓库里跑不通，等 P4 完成后才能用，形成循环依赖

### 3.13 授权确认流程的跨站请求保护（C25）

#### BDD-45: 授权确认端点拒绝跨站请求且不产生任何 Grant
- Given 受害者已登录（浏览器持有其会话 Cookie），攻击者在**另一个源**上构造了指向授权确认端点的跨站表单提交或链接请求
- When 该请求以受害者的浏览器发起（自动携带受害者的会话 Cookie）
- Then 同时满足两条判据：
  - **拒绝**：授权确认端点返回拒绝（403，或要求一次性校验值且该校验值缺失/不匹配），**不得返回 2xx**
  - **无副作用**：事后检查持久层，**该次请求没有产生任何 Grant 记录、没有签发任何 Token**（以授权记录/Token 计数在请求前后相等为证）
- **判据强度（必须显式满足，不得降级）**：**不得仅以 `SameSite=Lax` 作为通过依据**。理由：现状实测 `grep -rniE "csrf|xsrf"` 在三处 src = **0 命中**，`samesite="lax"` 4 处（`api/auth.py:110/168`、`share_service.py:312/323`）——即当前**零 CSRF 机制、只有 SameSite 单一防线**。故 PASS 须同时具备：
  - ① **跨源请求被服务端主动拒绝**的可复现证据（不是"浏览器没带上 Cookie 所以自然失败"）：验收须在**显式让请求携带受害者 Cookie** 的条件下构造（例如用测试客户端直接带 Cookie 发跨源请求），以排除"靠 Cookie 未发送而侥幸通过"
  - ② 存在**除 SameSite 属性之外**的服务端校验点（一次性校验值、来源校验等任一形式），且**移除/篡改该校验后同一请求变为成功**（反向对照：证明该机制确实在起作用，而非"恰好也返回了 403"）
- **Why ② 是关键**：只有正向的"被拒"无法区分"机制生效"与"CORS/Cookie 恰好没带上"；反向对照才能证明机制是原因。这与 BDD-30/31/32 的"反例对照"同一形态要求
- **不设实现绑定**：本条不规定用哪种 CSRF 防护形式（同步器 token / 双提交 Cookie / Origin 校验等均合法），只要求上述两条可观测判据成立——具体形式由 P2 定
- **说明（BLOCKER-4 修法）**：§10 首轮宣称「C1–C32 全部有对应 BDD」，但 C25 只落到 §7 Q8 与「P6 逐条验收」，BDD-42 只断言"拒绝→无 Grant / 同意→有 Grant"、**不含任何 CSRF 判据**——完成条件落到"待答问题"等于无验收。本轮新增本条并更新 §10 的 C25 行指向 BDD-45。编号追加在末尾（不重排 1–44，避免大范围改号风险）

---

## 4. 同类扫描（强制节）

> 判据：对关键符号全仓 grep，记录命中数量 + 文件清单 + 逐条判定。**"只此一处"也须显式写出。**

### 4.1 `require_admin` — 实际 9 个生产消费点

| 类别 | 命中 | 判定 |
|---|---|---|
| 定义 | `auth.py:203` | 本次关注（L3 判定入口） |
| docstring 提及 | `auth.py:206`、`auth.py:208` | 不处理（纯注释） |
| import | `api/admin.py:7` | 不处理 |
| **`Depends(require_admin)` 消费** | `api/admin.py:25, 33, 44, 55, 67, 80, 89, 98, 110` — **9 处** | **本次处理**：全部 admin 端点。改造须同批核对这 9 个端点在"合取规则"下的行为 |
| 测试 | `backend/tests/test_admin_perm.py` **13 处**（`grep -c "require_admin"` 实测；首轮写"8 处"是错的） | 本次回归护栏（BDD-12/14 相关） |

**结论**：P0 的「10 处」实为 **9 个端点**（差 1）。关键判断不变：**消费点集中在单一文件 `api/admin.py`**，这是本次改造中最易核对的一环。
**测试数口径更正（W-3）**：测试侧 `grep -c "require_admin" backend/tests/test_admin_perm.py` = **13**（不是 8）。差异不影响"生产消费点集中单文件"这一核心结论，但 P5 引用该测试文件做回归基线时须按 13 计数。

### 4.2 凭证类型判别分散点 — 新增第四类凭证必须同批改动的 5 处

| 符号 | 命中数 | 文件清单 | 本次处理判定 |
|---|---|---|---|
| `_looks_like_jwt` | **5** | 定义 `api/_shared.py:85`；消费 `auth.py:154`、`_shared.py:112`；import `auth.py:21`；**测试 `test_t082_dedup.py`（断言"全局唯一"）** | **全部处理**。注意 `test_t082_dedup.py` 断言该函数全仓只有 1 份定义——若新增判别逻辑复制该函数，此测试会变红（这是**有用的护栏**，不是障碍） |
| `API_KEY_PREFIX` | **8**（定义 1 + 生成 1 + 判别 4 + import 2）；另有 **2 处硬编码字面量** | 定义 `models.py:75` `="pv_"`；生成 `apikey_service.py:69`；判别 `auth.py:182`、`_shared.py:106`、`_shared.py:112`；import `auth.py:22`、`_shared.py:14`；**硬编码字面量 `"pv_"` 两处：`main.py:345`（`x_api_key.startswith("pv_")`）与 `main.py:351`（`token.startswith("pv_")`）** | **全部处理**。**W-2 更正**：首轮把这个点写成单数 `main.py:343`，实测 `:343` 只是注释行（`# Pass through user-level API keys (pv_ prefix) ...`），真正的硬编码是 **`:345` 与 `:351` 两处**。⇒ 中间件层漏改风险比首轮描述**高一倍**：新增第三类前缀时必须**同时**改这两行，只改一行会让「`X-API-Key` 载体放行但 `Authorization: Bearer` 载体仍被中间件拦」——两种载体行为分裂，而 BDD-38 恰好要求两种载体都必须成功 |
| `_is_global_api_key_auth` | **10** | 定义 `_shared.py:90`；消费 `api/entries.py:109/412/470/543`、`api/files.py:146/540`（**6 处**）；import ×2；**测试 `test_t082_dedup.py`（BDD-12 断言"全局唯一"）** | **全部处理**。这是**第三类凭据（master key）的独立判别路径**，与 `_looks_like_jwt` / `pv_` 前缀互不知情 |
| `.well-known` | **src 零命中** | 命中全在 `agate-workspace/tasks/TPV0105-mcp-oauth-remote/` 的旧任务文档 | **确认零命中**（P0 的"需复核"成立）。本次为**纯新增**，无既有实现可复用 |
| MCP 侧 token 转发点 | **2 处**（非 1） | `client.ts:39`（`request()` 业务调用）、`client.ts:136`（`validateToken` 反查 `/auth/me`）；另有 `client.ts:222` `fetchEntryRaw` 属**无凭证公网抓取**（只带 `X-PeekView-Source`，不发 token），不属转发点但属独立出站路径 | **全部处理**。P0 的"单一转发点"须更正为 2 处 |
| MCP 侧凭证判别 | **1 处** | `server.ts:104` `if (!authHeader.startsWith('pv_'))` → 401 `'Only PeekView API Key (pv_ prefix) is supported'` | **本次处理**：这是与后端并行且互不知情的第二套判别（BDD-33 的靶点） |
| `server.ts:190` | **1 处** | 把 `auth.userToken`（客户端原始 token）存入 session 上下文 | **本次处理**：A12 透传在 server 侧的落点 |

**结论**：凭证类型判别在**同一端内**就分散在 **4 处**（`auth.py:154`、`auth.py:182`、`_shared.py:106/112`、`main.py:345+351` 两行字面量），跨端另有 **2 处**（`server.ts:104`、`client.ts:39/136`）。**P0 known_risks 说的"三处"是低估**——实际须同批核对 **6 个判别点 + 中间件层 2 行字面量放行**。
> **W-2 补注（漏改风险）**：`main.py` 的中间件放行逻辑对 `X-API-Key` 与 `Authorization: Bearer` 是**两段独立代码**（`:345` 与 `:351`）。新增前缀时若只改一处，两种载体的行为会分裂——而 BDD-38 要求两种载体都必须成功。这是本任务里最容易漏、且漏了会被 BDD-38 抓到的点。

### 4.3 `get_current_user` — 16 个实际消费点

| 类别 | 命中 | 判定 |
|---|---|---|
| 定义 | `auth.py:138` | 关注 |
| 被依赖 | `auth.py:191`（`require_auth` 依赖它） | 关注 |
| docstring | `auth.py:207/210`、`main.py:343`（注释行，**非硬编码**——真正的硬编码在 `:345`/`:351`） | 不处理 |
| **实际消费** | `api/entries.py:105, 174, 224, 408, 466, 539`（**6 处**）；`api/files.py:191, 232, 311, 669`（`Depends`，**4 处**）+ **`api/files.py:473`（直接函数调用，非 Depends）**；`api/auth.py`（经 `require_auth`） | **全部处理**。`files.py:473` 是**直接调用**而非依赖注入——改造统一认证上下文时最容易漏的一处 |

**结论**：非测试 19 处命中中 **16 处为实际消费**。特别标 **`files.py:473` 直接调用**形态。

### 4.4 `can_read_entry` — **只有 1 个消费点**（P0 未点名的关键发现）

| 命中 | 判定 |
|---|---|
| 定义 `entry_service.py:89` | — |
| **消费 `entry_service.py:441`** | **唯一消费点** |
| 测试注释 `test_team_visibility.py:3` | 不处理 |

**但 L4 判断并未集中于此**——以下位置**自己散写了权限判断，不走 `can_read_entry`**：

| 位置 | 散写形态 | 判定 |
|---|---|---|
| `entry_service.py:806/808/813` | `if not entry.is_public and not is_admin and entry.owner_id != current_user_id` | **本次处理**（L4 统一入口的靶点） |
| `entry_service.py:1010/1015/1017` | 同上（delete 路径三连判） | **本次处理** |
| `share_service.py:51/129/169` | `if not is_admin and entry.owner_id != current_user_id` | **本次处理** |
| `team_service.py:86` | `if not is_admin and team.owner_id != current_user_id and not self._is_member(...)` | **本次处理** |
| `apikey_service.py:143` | `if not is_admin and api_key.user_id != user_id` | **本次处理**（L2/L4 混合） |
| `api/entries.py:47` | `if entry.owner_id == current_user.id or current_user.is_admin`（`_share_cookie_allowed_for_user`） | **本次处理** |
| `api/entries.py:392` | `if not is_admin and entry.owner_id != current_user.id` | **本次处理** |
| `api/files.py:506-518` | 复合条件（public / admin / owner / team） | **本次处理** |

**结论（P0 未记录）**：`can_read_entry` **不是**统一 L4 判定入口，实际有 **至少 8 个位置各自散写 L4 逻辑**。这是"L4 分散"的具体清单，也是 S1 设计"统一 L4 判定"时必须逐条对齐的对象。

### 4.5 `is_admin` — 103 处非测试命中（L3 散布）

| 区域 | 命中数 | 判定 |
|---|---|---|
| `api/entries.py` | 15 | 本次处理（主要 L4 散写区） |
| `services/entry_service.py` | 14 | 本次处理 |
| `cli.py` | 13 | **本次不处理**：CLI 本地直连 DB，不走 HTTP 认证链路；但受 BDD-38 兼容约束 |
| `services/admin_service.py` | 12 | 本次处理（管理端点） |
| `api/files.py` | 9 | 本次处理 |
| `api/auth.py` | 7 | 部分处理（登录/注册相关，`is_admin=is_first_user`） |
| `database.py` | 4 | 不处理（迁移逻辑） |
| `api/shares.py` | 3 | 本次处理 |
| `models.py` | 2 | 不处理（字段定义） |
| `apikey_service.py` | 2 | 本次处理 |
| `team_service.py` | 1 | 本次处理 |
| 其他（docstring/注释） | ~21 | 不处理 |

**结论**：`is_admin` 是 L3 的唯一载体，散布 **103 处**。任何"L2 与 L3 分离"的改造都必须核对这张表。P1 不逐条处理（属 P2/P4），但**清单已做实**。

**计数口径声明（避免被误读为数据错误）**：本节与上表的 **103 = 含 `is_admin` 一词的源码行数**（`grep -rn "is_admin" backend/peekview/ --include=*.py | wc -l`）。若改用**词频口径**（`grep -rho`，同一行出现两次计两次）则为 **141**。两个数字都对，差异纯属口径不同（一行可能同时含 `is_admin` 的赋值与判断）。本文一律采用**行数口径**；而 `require_admin` 的 9 是**端点口径**（`Depends(require_admin)` 出现次数）。三者不可互相加总或换算。

### 4.6 已存在但 P0 未纳入模型的凭证类型：Share Token

| 项 | 内容 |
|---|---|
| 载体 | `?share={token}` query + `peekview_share_{slug}` httpOnly cookie（`share_service.py:308/319`、`api/entries.py:74`、`api/files.py:171`、`_shared.py:29`） |
| 模型 | `EntryShare`（`models.py:370-404`）：`entry_id` / `token_hash`(SHA256, unique) / `token_prefix` / `expires_at` / `max_views` / `view_count` / `created_by` / `revoked_at` |
| 验证 | `share_service.verify_share_token`(:188) / `verify_share_cookie`(:234)：校验 `revoked_at IS NULL` + `expires_at` + `max_views`，**每次验证同步 `view_count+1`** |
| 消费点 | `api/entries.py:299`（`?share=`）、`api/entries.py:332/558`、`api/files.py:527/567`（cookie） |
| 实跑 | `?share=` 200 → `POST /entries/{slug}/shares/revoke {share_ids:[1]}` 200 `{"revoked_count":1}` → 再访问 **404** |
| **判定** | **本次处理（模型覆盖层面）**：这是第四类凭证，且**结构上已是一个 Grant**（资源范围/有效期/用量上限/授予者/可撤销/有状态）。必须进 §3.2 的 BDD-5；S1 须裁决"复用泛化 vs 新建"（§7 Q3）。**不重写其现有行为** |

### 4.7 CSRF / 授权确认流程（C25）

| 探测 | 结果 |
|---|---|
| `csrf\|xsrf` 三处 src 全量 grep | **0 命中** |
| Cookie 防护 | 仅 `samesite="lax"`（`api/auth.py:110/168`、`share_service.py:312/323`） |

**结论**：C25 的现状是「**只有 SameSite=Lax 单一防线，无 CSRF Token 机制**」。这不是"加固已有机制"，而是"新建机制"。本次处理：§7 Q8 定义"必须回答什么"（防护形式由 S1/P2 选），**验收由 BDD-45 承接**（跨站请求被拒 + 不产生任何 Grant + 不得仅以 `SameSite=Lax` 算通过）。

> **首轮的缺口（已修）**：首轮此处写"转成 §7 Q8 待答问题 + C25 属 P6 逐条验收项"——但 §7 是"待答问题"不是验收判据，而 BDD-42 只断言"拒绝→无 Grant / 同意→有 Grant"，**不含任何 CSRF 判据**。完成条件落到"待答问题"等于无验收。本轮补 BDD-45。

### 4.8 测试耦合面（改造会连带变红的既有测试）

| 耦合点 | 文件 | 影响 |
|---|---|---|
| `_looks_like_jwt` 全局唯一 | `test_t082_dedup.py:35-39` | 新增判别若复制函数 → **变红**（预期，护栏） |
| `_is_global_api_key_auth` 全局唯一 | `test_t082_dedup.py:44-48` | 同上 |
| `_prefers_json` 单测 | `test_content_negotiation.py:568+` | 改动 content-negotiation → 须同步 |
| Content negotiation 全域 | `test_content_negotiation.py`（B1–B13，约 20 个用例） | 新增 `.well-known` 路由若改动 catch-all 逻辑 → **大面变红** |
| MCP `pv_`/`authenticate` | 13 个 MCP 测试文件（`client.test.ts`/`server.test.ts`/`tools.test.ts`/`e2e/mcp-e2e.test.ts`/`integration/mcp-integration.test.ts` 等） | 改 `server.ts:104` → 连带 |
| `is_api_key_auth` 旁路 | `entry_service.py:997` + `api/entries.py:454` | 改删除权限 → `test_entry_lifecycle.py` 等 |

**结论**：改造的**回归面已登记**，P4 须逐项跑。P3 红灯批应至少覆盖 BDD-7/8/17/18/19/33/34（这些是可单测行为）。

---

## 5. D4 所需原料已备齐（粒度决策仍归 S1）

> D4 已定「scope 粒度由 58 API × 6 MCP 工具 × 实际风险表推出，顺序不可颠倒」。**P1 只备齐原料，不拍板粒度。**

### 5.1 58 个 API 操作分布（`app.openapi()` 实测）

| 分组 | 数量 | 路径 |
|---|---|---|
| `entries` | 16 | `POST/GET /entries`；`GET/PATCH/DELETE /entries/{slug}`；`/download`、`/raw`、`/reads`、`/files/{fid}`、`/files/{fid}/content`、`/files/{fid}/render`、`/shares`(GET/POST)、`/shares/revoke`、`/star`(POST/DELETE) |
| `admin` | 9 | `stats`、`cleanup`、`users`、`users/{id}`(DELETE)、`{id}/disable`、`{id}/enable`、`{id}/promote`、`{id}/demote`、`{id}/reset-password` |
| `teams` | 8 | `GET/POST /teams`；`GET/PATCH/DELETE /teams/{slug}`；`{slug}/leave`、`{slug}/members`(POST)、`{slug}/members/{uid}`(DELETE) |
| `auth` | 7 | `register`、`login`、`logout`、`me`(GET/PATCH/DELETE)、`change-password` |
| `apikeys` | 4 | `GET/POST /apikeys`、`DELETE /apikeys/expired`、`DELETE /apikeys/{id}` |
| `config` | 3 | `captcha`、`diagram`、`limits` |
| `captcha` | 3 | `challenge`、`redeem`、`siteverify` |
| `stars` | 2 | `GET /stars`、`DELETE /stars` |
| 非业务 | 6 | `GET /`、`/health`、`/llms.txt`、`/metrics`、`GET /{path}`（SPA catch-all）、`GET /{slug}/raw`（短链） |
| **合计** | **58** | 与 P0 完全一致 |

> **更正 P0 3.7**：P0 写 "root 6"，实为上述 6 个非业务路由，其中 **`GET /{path}` 与 `GET /{slug}/raw` 是 catch-all**——新增 `.well-known` 必须排在它们之前（BDD-19）。

### 5.2 MCP 6 工具 → 后端 API 映射

| MCP 工具 | 模式 | 后端 API |
|---|---|---|
| `create_entry` | remote | `POST /api/v1/entries` |
| `publish_files` | local | `POST /api/v1/entries`（覆盖路径） |
| `get_entry` | 通用 | `GET /entries/{slug}` + `/raw` |
| `list_entries` | 通用 | `GET /api/v1/entries` |
| `delete_entry` | 通用 | `DELETE /entries/{slug}` |
| `list_teams` | 通用 | `GET /api/v1/teams` |

**MCP 覆盖面 = 6 个 API（约 58 的 10%）**：不含 admin(9) / apikeys(4) / auth(7) / stars(2) / shares(3) / files 子路径(3) / teams 写(5) / config(3) / captcha(3)。
→ **这是 D4 粒度决策的关键事实**：若按"MCP 工具"推 scope，会天然漏掉 90% 的 API；若按"API"推，MCP 侧只能用到很小一个子集。**S1 必须显式选择基准并以这张表为证据**。

> 另：`client.ts:206 fetchEntryRaw` 是 MCP 的**无凭证公网抓取**路径（供 MCP 反查任意 host 的公开 entry），不在 6 工具中，但属出站威胁面，S4 须纳入。

---

## 6. 待确认清单

`[NO_NEED_CONFIRM]`

**无任何未决的待人工确认项（NEED_CONFIRM 标记）**。理由：D1/D4/8.3 已由用户裁定；S0 复核未发现足以推翻它们的实际技术约束（未触发 8.5 三件套）；其余 D2–D3、D5–D12 的**答案**本就属 S1，P1 只需把它们转成必答问题（§7），不构成"待人工定夺"。

已采纳的倾向项：

`[SUGGEST: 推荐把 Share Token 纳入统一凭证/授权模型（而非视作独立的分享功能），理由见 §4.6——它已具备 Grant 的五项结构特征且撤销零延迟，若另建一套 Grant 将产生同端内双语义漂移。已采纳，转成 BDD-5 的覆盖判据。]`

`[SUGGEST: 推荐 C22 的撤销延迟判据写成「测量脚本可用 + 报告含方法/实测值/环境三字段」，不写具体毫秒阈值，理由：D3 未裁决撤销机制，先写数值会在 S1 裁决后自相矛盾（P0 U4 已承认阈值未定）。已采纳，转成 BDD-21。]`

---

## 7. S1 必须回答的问题（P1 只定义"要回答什么"，不定义答案）

| # | 问题 | 关联 | 为什么 P1 不能替答 |
|---|---|---|---|
| Q1 | 四类凭证（会话 JWT / 用户 API Key / 全局 master key / Share Token）如何**无歧义**区分？判别失败如何不降级？ | D2、BDD-10 | 涉及 §4.2 的 6 个判别点 + 1 处中间件放行的具体落点 |
| Q2 | 无状态 Token 如何做到**可验证的即时撤销**？是否必须引入有状态校验？多实例如何传播？ | D3、BDD-20/21/22 | 现有三条参照（disable/撤销 Key/撤销 share）都是"查库"模型；OAuth 是否沿用需选型 |
| Q3 | **`EntryShare` 是复用泛化成 Grant，还是另建 Grant 体系？** 若另建，两者关系如何定义、如何避免双语义漂移？ | §4.6、BDD-5 | 影响数据模型与迁移范围，属架构决策 |
| Q4 | `pv_` 全权语义的处理：保留现状 + 显式记风险，还是提供**可选**限权能力？ | D5、BDD-12 | D4 已收窄可行空间（不得全面改造），二选一须 S1 结合工作量定 |
| Q5 | MCP 四类部署场景（本机/局域网/远程/第三方托管）各自认证方式？是否需要 stdio？ | D6、BDD-33/37 | 需与用户确认场景优先级（P0 U3 明确未定） |
| Q6 | 下游凭证问题：token exchange？按场景分凭证？MCP 作为独立 RS 后再取下游凭证？ | D7、BDD-34 | 三条路线安全性/复杂度/成本差异大 |
| Q7 | 组件选型：Python 侧与 Node 侧各选什么？须计入 8.1.1 的框架适配工作量 | D8、C7 | P0 8.1.1 已核实 authlib AS 集成只覆盖 Flask/Django；MCP SDK 1.29.0 含 `server/auth/` 但 `MCP SDK ≠ 完整 AS` |
| Q8 | CSRF 与授权确认流程如何保护？ | C25、§4.7 | 现状零机制，须新增 |
| Q9 | Token 生命周期：有效期、是否 refresh、轮换策略（**必须成对裁决**） | D9 | 旧方案（TPV0105）在此自相矛盾过 |
| Q10 | 管理员配置边界：哪些实例级、哪些用户级？关闭 OAuth 的实例如何表现？ | D10、BDD-24 | 影响 frontmatter/配置面 |
| Q11 | 迁移与兼容：现有 `pv_` 用户如何不受影响？旧 Token 如何处理？回滚路径？ | D11、BDD-38 | 依赖 Q3/Q4 的结论 |
| Q12 | 四层关系的验证位置：L1/L2/L3/L4 各在哪一层代码验证？两端（Python/Node）如何不漂移？ | D12、BDD-3/33 | 决定 S2 的模块划分 |
| Q13 | **Scope 粒度**：以 58 API 为基准还是以 6 MCP 工具为基准？同质风险组如何划分？ | D4、BDD-29 | 原料已备（§5），但划分是架构决策 |
| Q14 | **`EntryShare` / share token 在 I1–I3 合取模型中的位置**：是否需要引入 scope？若不需要，I2「缺省拒绝」如何与其既有放行行为共存？ | §4.6、§7 Q3、BDD-5/31 | share token 是**无 scope 但能读私有资源**的既有路径，且当前行为 = **放行**。若 S1 判其属 Grant 类，I2「授权范围信息缺失 ⇒ 缺省拒绝」与它**直接冲突**（按 I2 它今天就该被拒，但现状是 200）。这是 P0 U14「现有路径是否隐含『无 scope = 无限 scope』默认值」的未闭合处——必须由 S1 在"给它补 scope 语义 / 给它 I2 豁免并写明理由 / 判它不属 Grant 类"之间裁决，P1 不能替答（涉及数据模型方向） |
| Q15 | **`allow_local` 旁路（未认证即可删除任意 entry）如何处理**：是本次一并收口，还是显式登记为已知风险并给出部署前置条件？ | §1.2 表四 delete 列、BDD-2 | 实测：`server.api_key` 为空时 `allow_local = no_server_auth and current_user is None`（`api/entries.py:477`）使**无凭证 / 过期 JWT / 错签名 JWT 的 DELETE 均返回 200 且资源真被删除**（§1.2 表四 ※ 注）。这既是既有缺陷、又与本任务「统一授权判定」目标同域，但收口它会改变既有部署行为（local 模式语义），属产品/兼容判断，P1 不拍板 |
| Q16 | **admin 在 I1–I3 合取模型中的位置**：admin 是"绕过 L4 的旁路"还是"合取式中一个可满足的因子"？ | §8.3 的 I3、BDD-32 | 现实现 `can_read_entry` 首行 `if entry.is_public or is_admin: return True`（`entry_service.py:97`）——**admin 直接短路 L4**；而 I3 要求"L4 不被 L2 短路"。BDD-32 是正确的新增要求，但两者不兼容，P2/S1 必须显式定义 admin 的位置，否则 I3 与现有 admin 语义冲突 |

---

## 8. 裁剪说明

### 8.1 机器字段（**权威值在文件头 frontmatter，本节不复制**）

| 字段 | 值 | 说明 |
|---|---|---|
| `risk_level` | `high` | 涉及凭证签发与权限判定，判错后果是越权访问 |
| `ceremony` | `full` | high + 三端 + 用户可见页面 + 可能有 schema 变更 |
| `phases` | `P1 P2 P3 P4 P5 P6 P7 P8` | 全量，无裁剪（见 8.2） |
| `packages` | `peekview` `mcp_server` `frontend-v3` `docs` | **4 个受影响模块，但只有 2 个独立发版单元**——见下方发版单元说明 |
| `domains` | `backend` `frontend` `mcp` `security` | 4 个域 |
| `ui_render_shape` | `layout` | 布局型（判定依据见 9.2） |
| `ui_ux_dimensions` | `布局结构` `交互行为` `视觉呈现` | 三维均在分类框架内 |

> **发版单元说明（BLOCKER-6，P8 releaser 必须按此执行）**：**独立发版单元 = `peekview`、`mcp_server` 两个**；`frontend-v3` 与 `docs` 是**受影响模块、无独立版本槽**，其 `bump_type` 随主包：
> - `peekview` ↔ `backend/pyproject.toml` `name="peekview"` + `VERSIONS.json` 键 `peekview`
> - `mcp_server` ↔ `packages/mcp-server/package.json` `name="@peekview/mcp-server"` + `VERSIONS.json` 键 `mcp_server`
> - `frontend-v3` — `frontend-v3/package.json` `name=peekview-frontend-v3`，但版本由 `scripts/sync_versions.py` 从 `peekview` 键联动，**不是独立槽**；`Makefile:373` 的 `PV_CHANGED` 判定包含 `frontend-v3/`
> - `docs` — `Makefile:373-377` 的 ship 判定只有 `PV_CHANGED`（`backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json`）与 `MCP_CHANGED`（`packages/mcp-server/`）两条，**无 docs 分支** ⇒ 不单独发版
>
> **保留 4 个而不是收窄成 2 个的理由**：`frontend-v3`/`docs` 保住 P7 一致性检查的跨文件核对面（项目先例 TPV0104 即用 `[peekview, frontend-v3, docs]` 并通过 P8）。**P8 只须对 `peekview`、`mcp_server` 两个包执行 bump/发布检查，不要误以为要跑 4 个独立发版。**
>
> **`change_type` 字段已删除**（BLOCKER-5）：P1 首轮声明 `change_type: refactor`（"仅改内部实现、不改外部行为"），但本任务新增大量当前不存在的外部行为（`.well-known` 端点、AS 模块、两个新页面、MCP OAuth 链路），且该声明与 §8.2「P3 保留理由：risk=high 必须走 TDD 红灯」**自相矛盾**（refactor 口径令 P3 跳过红灯）。`refactor` 是当前唯一受支持的枚举值，不能改成别的值，故**删除字段**（缺省 = 功能任务）：P3 走功能任务的 TDD 红灯口径，P6 走结构化 `results` 口径。

> **不在此处重复 `yaml` 围栏块**：正文同名 YAML 块会与 frontmatter 产生"同名双份"歧义。唯一权威为文件头 `---` 块（已由 `agate-md-field-set` 写入、`check-frontmatter.py` 校验通过 exit 0）。

### 8.2 逐阶段保留理由（**全部 8 阶段，无裁剪**）

| 阶段 | 保留 | 理由 |
|---|---|---|
| **P1** | ✅ | 不可裁（核心阶段） |
| **P2** | ✅ | 不可裁。**本任务 backend + security 域，按项目 AGENTS.md「agate v0.45.0 起 backend 域任务 P2 强制派发 plan-eng-review 评审」**；且 D1「逻辑独立部署内置」的三条可判定含义、8.3 的 I1–I3 都需在 P2 落成设计 |
| **P3** | ✅ | 有大量可单测行为：`_prefers_json` / `.well-known` 双 Accept（BDD-16/17/18）、凭证判别降级（BDD-10）、I1/I2/I3（BDD-30/31/32）、撤销（BDD-20）、MCP 判别一致性（BDD-33）、CSRF 主动校验（BDD-45）。**risk=high 必须走 TDD 红灯**（`change_type` 已删除 ⇒ 走功能任务口径，红灯不跳过） |
| **P4** | ✅ | 不可裁（实现阶段） |
| **P5** | ✅ | 不可裁。三端测试基线已实测（1226 / 1531 / 278），改动面横跨三端 |
| **P6** | ✅ | 不可裁。**有用户可见页面**（授权确认页 + 已授权应用管理页），必须 Playwright 实跑 + 截图；且 BDD 逐条实跑为 C32 要求 |
| **P7** | ✅ | 跨前后端 + MCP **三端 4 个受影响模块**（`peekview` / `mcp_server` / `frontend-v3` / `docs`）改动 → 必须一致性检查。P7 的跨文件核对面按这 4 个模块做；**发版单元仍只有 2 个**（见 §8.1 发版单元说明） |
| **P8** | ✅ | 有用户可见改动（新增两个页面、`.well-known` 端点、配置项）→ CHANGELOG + 版本发布准备不可省。**只对 `peekview`、`mcp_server` 两个独立发版单元 bump** |

**`phases` ∪ `pruned` = {P1..P8}（全量），`pruned` 为空。**

### 8.3 裁剪风险评估

无裁剪 → 无跳过风险。补充说明两项时间成本与对应的价值：

- **P2 双评审**（plan-eng-review，因 backend 域）：本任务核心是权限判定与凭证签发，设计错误代价是越权访问，评审成本远低于返工成本
- **P6 Playwright 实跑**：`frontend-v3/e2e/` 有 46 个既有 spec 但**无 auth/oauth 类覆盖**（§1.4），故本次需新建 spec，不能复用；`playwright.config.ts` 刻意不配 `webServer`，必须走 `make debug`（`:8888` 隔离），不可指向生产

### 8.4 ceremony 选择：`full`

理由：`risk_level=high` + 涉及凭证签发与权限判定 + 跨三端 + 有用户可见页面 + 有 schema 变更可能（Q3 决定）。`full` 档要求 `phases` 含 P7（已满足）。**不适用** `thin` 档——本任务没有任何"低风险可薄化"信号。

---

## 9. 能力需求声明

```yaml
capability_requirements:
  - need: browser-visual-verification
    why: P6 验收需对「已授权应用」管理页与「授权确认页」做真实视觉/交互验证（BDD-40/41/42/44）
    available:
      - "vision-engine skill（DSH 会话已加载，vision-helper 子 agent 可派）"
      - "playwright-cdp skill（Chrome CDP localhost:18800, connectOverCDP）"
      - "mcp__pwtest__* / mcp__pwuser__* Playwright MCP 工具"
    status: available

  - need: isolated-runtime-verification
    why: S0/P6 需要真实 HTTP 往返验证 .well-known、凭证矩阵、撤销时序，不得用 mock 声明
    available:
      - "make debug（127.0.0.1:8888 + /tmp/peekview-debug/）"
      - "本项目 venv backend/.venv/bin/python + TestClient + 项目内临时数据目录"
    status: available

  - need: two-端-cross-stack-verification
    why: BDD-33/34/35 需要同时驱动 Python 后端与 Node MCP Server，验证两侧判别一致
    available:
      - "packages/mcp-server 单测（vitest 18 files / 278 tests，已实测全绿）"
      - "mcp-server tests/e2e/ 与 tests/integration/（需 debug backend）"
    status: available

  - need: oauth-protocol-conformance-reference
    why: BDD-16/17/18 需判定 .well-known 响应是否"符合协议要求"，需要权威协议文本作对照
    available:
      - "RFC 8414 / RFC 9728 / MCP 授权规范（会话内 web_fetch 可取得）"
    status: supplementable
    supplement_note: "派发 P2/P6 时在 dispatch-context 注入所需 RFC 章节号；不可依赖模型记忆"

  - need: external-network
    why: 验证"OAuth 启用不引入外部依赖"（BDD-25）需确认无出站请求
    available: []
    status: available
    note: "本任务 BDD-25 要求的是『无外部请求』这一否定性断言，恰可在无外网环境验证——不需要外网"
```

**`requires_minimal_validation: true`** — 本任务依赖浏览器行为与安全模型（Cookie 属性、content-negotiation、跨源请求），P2 architect 须据此产出 `minimal_validation` 块并给出 `result: confirmed`。

### 9.1 verification_env

```yaml
verification_env: "debug backend http://127.0.0.1:8888（隔离数据 /tmp/peekview-debug/）+ 可选 debug-extra 实例（:889x，验证多实例撤销传播假设）"
verification_env_budget: "止损轮次 2（独立计数，不占 retries[P5]）；轮次追踪由主 Agent 在 dispatch-context 记录"
```

> 跨调用保活注意：`:8888` 服务存活跟随起它的那条调用，须挂在持续 running 的后台 job 下托底（项目 `AGENTS.md`「跨调用起服务的正确姿势」）。

### 9.2 UI/渲染形态声明与判定依据

- **`ui_render_shape: layout`（布局型）**。判定依据：本次前端改动是**常规页面与列表/弹窗**——新增一个「已授权应用」管理区域（列表 + 撤销按钮）与一个「授权确认」页（表单 + 同意/拒绝按钮）。不涉及 Canvas / WebGL / OpenGL / 地图 / 数字地球 / 图表渲染 / 模型 / 特效，也不涉及时序动画或帧序列。故属布局型，不适用渲染组件型与时序特效型的量化判据（渲染输出 diff / 帧时序对齐 / 动效关键帧）。
- **`ui_ux_dimensions: [布局结构, 交互行为, 视觉呈现]`**（常规布局型的典型三维护）。
  - **布局结构** → BDD-41（桌面/移动双视口下区域可达且无需横向滚动）
  - **交互行为** → BDD-40（列表条数、撤销后条数变化）、BDD-42（拒绝即不授权）
  - **视觉呈现** → BDD-44（人工体验：按文档 seed 后页面有内容，非空态）
- 三个维度均在 `_FRAMEWORK_DIMS`（布局结构/渲染正确性/交互行为/动效时序/视觉呈现）内，无扩展维度。

---

## 10. 需求→BDD 覆盖对照

| C# | 完成条件 | 覆盖 BDD |
|---|---|---|
| C1 | 真实现有代码证据 | BDD-1 |
| C2 | 公开与匿名行为明确描述 | BDD-2 |
| C3 | 六元关系明确 + I1–I3 | BDD-4、BDD-30/31/32 |
| C4 | 四层职责明确 + L2/L3 不合并 | BDD-3 |
| C5 | MCP Client/AS/RS/API 协议角色 | BDD-4、BDD-36 |
| C6 | MCP Token 与 API Token 的 audience 与身份传递 | BDD-6、BDD-23 |
| C7 | 技术选型有比较与依据 | **无行为 BDD —— 落点 = P2 设计文档（§7 Q7 的回答）** |
| C8 | 无效凭证与匿名正确区分 | BDD-7、BDD-8 |
| C9 | 无效 OAuth Token 不静默降级 | BDD-9 |
| C10 | API Key 保留 + 权限模型明确 | BDD-11、BDD-12 |
| C11 | 现有登录保留 | BDD-13 |
| C12 | 用户禁用后不能继续访问 | BDD-14（+ BDD-15 记录缺口） |
| C13 | Grant 与 Client 授权关系 + 撤销传播 | BDD-4、BDD-40 |
| C14 | OAuth 可选启用/关闭 | BDD-24 |
| C15 | 自部署独立运行 | BDD-25 |
| C16 | Scope 不扩大用户权限 | BDD-30 |
| C17 | Streamable HTTP MCP + OAuth 端到端 | BDD-36 |
| C18 | MCP 不能绕过后端权限 | BDD-35 |
| C19 | `.well-known` 符合协议（**含 `Accept: application/json`**） | BDD-16、BDD-17、BDD-18、BDD-19 |
| C20 | STDIO 不作为默认验收 | BDD-37 |
| C21 | 四类撤销各自可验证生效 | BDD-20 |
| C22 | 撤销延迟有量化指标 + 测量方法 | BDD-21 |
| C23 | 不存在绕过撤销的路径 | BDD-22 |
| C24 | 错误 aud/iss/scope 全被拒 | BDD-23 |
| C25 | CSRF 与授权确认流程保护 | **BDD-45**（跨站请求被拒 + 不产生 Grant + 不得仅以 SameSite 算通过）；§4.7 现状登记 |
| C26 | 现有 API Key 客户端兼容 | BDD-38 |
| C27 | 公开资源与匿名访问兼容 | BDD-2、BDD-8 |
| C28 | 读写删下载均有权限测试 | BDD-39 |
| C29 | OAuth 关闭时原有功能正常 | BDD-24 |
| C30 | 自动化测试/安全测试/部署验证 | BDD-1、BDD-39 + 全 BDD 的自动化形式 |
| C31 | 配置/迁移/升级/回滚文档 | **无行为 BDD —— 落点 = P8 文档清单**（§2.6.1 登记隐含需求；另含 BDD-44 前置的"seed 章节须含授权步骤"一项） |
| C32 | 可复现验证证据 | BDD-1、BDD-21、BDD-36 |

**覆盖结论（BLOCKER-4 修法：把"有 BDD"与"落 P2/P8"两件事分开说，不再混为一谈）**：

C1–C32 **全部有覆盖**，但按覆盖形态分两类，措辞不再含混：

- **有行为 BDD 直接验收（30 项）**：C1 C2 C3 C4 C5 C6 C8 C9 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 **C25** C26 C27 C28 C29 C30 C32。其中 C25 本轮由 BDD-45 承接（首轮 C25 只挂 §7 Q8 + "P6 逐条验收"，而 BDD-42 不含任何 CSRF 判据 ⇒ 当时"无遗漏"的说法不成立）。
- **无行为 BDD，落点为下游阶段产出物（2 项，须在对应阶段验收）**：
  - **C7（技术选型有比较与依据）** → 落点 = **P2 设计文档**（回答 §7 Q7）。验收形态：P2-design.md 含候选方案比较与选型依据，由 P2 评审核对。**不能挂在 P6 的 BDD 逐条实跑里**——它不是行为。
  - **C31（配置/迁移/升级/回滚文档）** → 落点 = **P8 文档清单**。验收形态：P8 交付的文档文件中含四类章节（配置/迁移/升级/回滚），由 P8 核对。另含 BDD-44 前置的"seed 章节须写明如何产生至少 1 条授权记录"。

**⇒ 复核结论：新增 BDD-45 后，"无遗漏"现在成立；但它成立的方式是"30 项有行为 BDD + 2 项明确的下游文档落点"，而不是"32 项都有 BDD"。C7/C31 不得被计入 P6 的 BDD PASS 总数。**

---

## 11. 与 D1/D4/8.3 的一致性声明

| 已定决策 | P1 如何遵守 |
|---|---|
| **D1（AS 逻辑独立、部署内置）** | 拆成 BDD-26（代码边界）、BDD-27（不新增部署单元）、BDD-28（状态可分离）三条可二值判定。**P1 不选具体库、不定模块文件名** |
| **D4（最小 Scope、粗粒度、粒度由表推出）** | BDD-29 把"由表推出"写成可判定条件（表存在 + 58+6 行齐全 + 类别数 ≤ 同质组数 + 无预设细粒度）。§5 备齐原料。**P1 不给 scope 字符串** |
| **8.3（三类权限合取）** | BDD-30（I1 交集非并集）、BDD-31（I2 缺省拒绝）、BDD-32（I3 L4 不被 L2 短路），三条均带**反例对照**以保证判据有区分力。**admin 在合取模型中的位置须由 P2 显式定义**（现状 `entry_service.py:97` admin 直接短路 L4，与 I3 不兼容）——见 §7 Q16 |
| **8.5（不重开原则）** | S0 复核**未发现**足以推翻 D1/D4/8.3 的实际技术约束，故不触发"证据+影响+替代方案"三件套，不标待人工确认项（NEED_CONFIRM 标记） |

---

## 12. S0 未覆盖项与后续补充点

| 项 | 状态 | 处理 |
|---|---|---|
| 生产 DB 表数量（P0 U10） | **未查**（禁触 `~/.peekview/`） | 以 `models.py` 的 table 类 + grep 零命中替代佐证；如需精确计数，P5 在隔离实例用 `sqlite3 /tmp/peekview-debug/peekview.db ".tables"` |
| 多实例撤销传播 | **未验证** | BDD-21 要求报告注明"测量环境（实例数）"；多实例假设由 S1/D3 裁决后验证 |
| authlib 的 AS 集成层覆盖率（U12） | **未独立复核** | 属 S1/D8 输入；P1 只把它当"待 S1 确认的前提"，不写进任何 BDD 判据 |
| E2E 基建支撑度（U6） | **部分验证**：46 spec 存在、无 auth/oauth 类 | BDD-40/41/42/44 需新建 spec；P6 降级路径 = 截图 + 像素/文本断言 + 人工复核记录 |
| **`PEEKVIEW_SERVER__API_KEY` 对 `.well-known` 的影响（U9，本轮由"未验证"升级为"已实测"）** | **已实测**（§1.6 表）：未设 → `*/*`=200 text/html、`application/json`=404 Entry not found；**已设 → 两种 Accept 均 401，中间件层即拦截，端点自身不被调用** | 该变量已**接入 BDD 判据**：BDD-16/17/18 各声明"两种配置分别验收"（这是 W-10 的修法）；BDD-2 的 delete 列同样要求两配置分别记录。**P6 不得只在未设 master key 的 debug 实例上验收本组三条** |
| 生产配置下 `pv_` 全权是否同样成立（U9 的另一半） | **未验证**（仅隔离环境） | 生产配置差异仍可能影响中间件分支；S5（部署验证）时补。**注意与上一行区分**：`.well-known` 的配置依赖已实测闭合，`pv_` 全权在生产配置下的表现仍未验证 |
| `PEEKVIEW_AUTH__SECRET_KEY` 设置的副作用 | **已发现并在 progress 记录**：设该 env 会使 `PeekConfig.__init__`(config.py:436-440) 跳过 captcha 关闭的 debug 默认 → 后续注册全部 401 `CAPTCHA_REQUIRED` | 验证脚本须用 `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`；此为**陷阱**，P5/P6 复跑时注意 |
