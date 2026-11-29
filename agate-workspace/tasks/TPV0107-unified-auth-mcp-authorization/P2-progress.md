---
phase: P2
task_id: TPV0107
type: progress
parent: P1-requirements.md
trace_id: TPV0107-P2-progress-20261129
status: done
created: 2026-11-29
agent: architect
---

# P2-progress (architect)

## [start] 2026-11-29 读派发单
- 已读 orchestrator-template.md / architect.md / P2-dispatch-context-architect.md
- 已定决策 D1/D4/8.3 记录在案；Q15 边界（不纳入范围但需登记 + S2 覆盖 delete_entry 路径）
- 硬性规格 8 条确认（frontmatter 四字段 / 候选≥2 / UI 节 / gate_commands 脚本写 / files_to_read / env_constraints / minimal_validation 必做 / dispatch_plan）

## [read] P1-requirements.md（1014 行，主输入）已读完
- 45 BDD 位置：3.1 基线(1-2)、3.2 四层模型(3-6)、3.3 无效凭证(7-10)、3.4 APIKey/登录(11-15)、3.5 .well-known(16-19)、3.6 撤销(20-23)、3.7 OAuth 可选性(24-28)、3.8 scope/I1-I3(29-32)、3.9 MCP(33-37)、3.10 兼容(38-39)、3.11 前端(40-43)、3.12 人工(44)、3.13 CSRF(45)
- §4 同类扫描：require_admin 9 端点 / 判别点 6+2 行字面量 / get_current_user 16 消费 / can_read_entry 1 消费+8 散写 L4 / is_admin 103 行 / share token Grant 同构 / CSRF 零机制
- §5：58 API 分布 + MCP 6 工具映射（MCP 仅覆盖 58 的 10%）
- §7 Q1–Q16 全部待答；Q14/Q16 为语义冲突点
- §9.2 ui_render_shape=layout，三维度 布局结构/交互行为/视觉呈现
- frontmatter: packages[peekview,mcp_server,frontend-v3,docs] domains[backend,frontend,mcp,security] risk=high ceremony=full

## [read] P0-brief 关键节（4.1 产品原则 P1-P13 / 4.2 MCP / 4.3 权限 / 5.2 非目标 / 8.1 D1 / 8.2 D4 / 8.3 合取 / 8.5 不重开）
- P12 优先复用成熟实现；8.1.1 authlib AS 集成只覆盖 Flask/Django，rfc6749 核心框架无关（0 次 flask/django 命中）
- 8.3 I1/I2/I3 定义与反例

## [minimal_validation-1] 依赖事实核实（authlib / MCP SDK）
- `pip download authlib==1.9.10 --no-deps` 成功 → 解包 `authlib/integrations/` 确认：**无 starlette_oauth2 / fastapi_oauth2**；只有 flask_oauth2 / django_oauth2 服务端集成（starlette_client 是**客户端**方向）。P0 §8.1.1 断言「AS 集成层只有 flask/django」**成立**。
- `authlib/oauth2/rfc6749/` 全套核心在（authorization_server / grants{authorization_code, client_credentials, refresh_token, implicit, resource_owner_password_credentials} / token_endpoint / resource_protector / authenticate_client / requests / errors）→ **协议核心可用，框架适配须自写**。
- MCP SDK 实测 **1.29.0**，`dist/esm/server/auth/` 存在且**远不止「含 auth」**：`router.d.ts` 导出 `mcpAuthRouter` / `mcpAuthMetadataRouter` / `createOAuthMetadata` / `getOAuthProtectedResourceMetadataUrl`；`handlers/` = authorize|metadata|register|revoke|token；`middleware/` = bearerAuth|clientAuth|allowedMethods；`provider.d.ts` 定义 `OAuthServerProvider` 接口（authorize/exchangeAuthorizationCode/exchangeRefreshToken/challengeForAuthorizationCode/verifyAccessToken/revokeToken/clientsStore）。`router.js:97/99` 直接挂 `/.well-known/oauth-protected-resource` + `/.well-known/oauth-authorization-server`。
  → **P1/P0 的「MCP SDK ≠ 完整 AS」需修正口径**：MCP SDK 提供**Express 系 AS 路由骨架 + provider 接口**，但 provider（授权逻辑/存储/用户体系）必须自实现；且它只能在 **Node 进程内**生效，不能作为 PeekView(Python) 的 AS。→ Q7 的关键分叉点。

## [minimal_validation-2] 实跑结果（5 组探针，全部隔离在 .agate-tmp/p2-arch/）
脚本：`probe_wellknown2.py` / `probe_semantics.py` / `probe_semantics2.py`（不入库）

### MV-A `.well-known` 注册点（决定性）
| 情形 | Accept */* | Accept application/json | Accept text/html |
|---|---|---|---|
| 现状（无路由，catch-all 吞） | 200 text/html | **404 Entry not found** | 200 text/html |
| **注册在 `_setup_static_files(app)` 之前** | **200 application/json** | **200 application/json** | **200 application/json** |
| 注册在其之后 | 200 text/html | 404 Entry not found | 200 text/html |
⇒ **BDD-16/18/19 的机制已实证**：注册点决定一切；Accept 三分支全一致。**不是"设计推测"**。

### MV-B 中间件层（PEEKVIEW_SERVER__API_KEY 已设）—— P1 §1.6 断言复现
| 情形 | 结果 |
|---|---|
| 已设 master key，.well-known 注册在 static 之前，**不带凭证** | 401 UNAUTHORIZED（三种 Accept 全 401）|
| 同一实例，**带 master key 的 Authorization** | 200 application/json |
⇒ 中间件 401 在端点之前生效，**与 Accept 无关**（与 P1 §1.6 一致）。设计必须把 `.well-known` 显式加入中间件放行面（不能只加路由）。

### MV-C Q14 EntryShare（现状=放行，与 I2 直接冲突）✅实证
- anon GET 私有 entry（干净 cookie jar）→ **404**（防枚举基准正确）
- `POST /entries/priv-1/shares` → 201，`share_url` 含 `?share=` token
- anon `GET /entries/priv-1?share=<token>` → **200**（无任何 scope 数据，却放行读私有资源）
- 同 cookie jar 不带 `?share=` 再 GET → **200**（share cookie 单独即放行）
- DB: `EntryShare` rows=1, `revoked_at=None`, `view_count=1`（有状态、每次验证自增）
⇒ Q14 三选一必须裁决，且「判它不属 Grant 类」也不成立（它有资源范围+有效期+用量上限+授予者+可撤销五项 Grant 特征）。

### MV-D Q16 admin 短路 L4 ✅实证
- `can_read_entry(public, anon)` = True
- `can_read_entry(private, anon)` = False
- `can_read_entry(private+team_id=9, user_id=2 非成员, is_admin=True)` = **True**（team 成员关系根本未被查询）
⇒ 现状 admin 是「绕过 L4 的旁路」，与 8.3-I3 不兼容，Q16 必须裁决。

### MV-E Q1 cookie 分支无类型判别 ✅实证
- `Cookie: peekview_token=totally-garbage-not-a-jwt` → `/auth/me` **401**（当匿名，非 5xx，无降级提权）
- `Authorization: Bearer not.a.jwt.at.all`（3 段）→ **401**（`_looks_like_jwt` 只判段数，误判后 decode 失败 → None）
- cookie 垃圾串访问匿名允许端点 `/entries` → 200（与匿名等价）
⇒ **判别失败不降级**这一性质现状已满足；Q1 的设计目标是把"隐式形状判别"变成显式 `typ` 判别并保持该性质。

### MV-F Q8 CSRF 现状 ✅实证
- 跨源 PATCH（`Origin: https://evil.example` + 受害者 peekview_token Cookie）→ **200（成功改数据）**
- 同源 PATCH 同 cookie → 200（对照）
⇒ 现状**零服务端跨源校验**，BDD-45 的反向对照（移除该校验→变成功）在现状下退化为"恒成功"，故必须**新建**校验点。

### MV-G Q2 撤销模型可行性 ✅实证 + 度量
- 登出后旧 JWT → `/auth/me` **200**（登出不吊销）；与 P1 §1.5 U11 一致
- 延迟度量：`/auth/me` via JWT = **1.51 ms/req**（含 1 次 users 行查库）；via `pv_` = **1.53 ms/req**（含 1 次 api_keys 行查库 + SHA256）
⇒ 两条既有路径**本来就每请求查库**。OAuth access token 走"每请求查 as_token 行"是同量级成本，不是新增架构代价。**Q2 → 有状态校验（查库）为默认，无需缓存层**。

## [PROD_NOT_TOUCHED] 全程未触碰 :8080 / ~/.peekview/ / pipx

## [read] P1-review 10 条 WARNING（含「新1~新6」）
- 新1 BDD-1 探针未 git add（`??`）→ 主 Agent P1 commit 时闭合，非 P2 责任
- 新2 探针 ruff SIM115 4 处（scripts/ 不在 lint 门禁面）→ 影响 gate_commands 可否加扫 scripts/
- 新3 探针 team entry owner 与 BDD-2 Given 不符（数值不受影响）
- 新4 BDD-28 尾句两分支互斥 → **P2 须裁决分支**（归入 Q11/Q3 一侧）
- 新5 BDD-44「18 entry」实为 24 → P4 顺手更正
- 新6 Q15 无验收落点 → **P2 评审须显式留痕该裁决**（我在影响面梳理+Q15 节留痕）

## [read] 关键源码直读（不是凭印象）
- `auth.py:138-189` get_current_user：优先级 header JWT > **cookie（无类型判别）** > pv_；单一 `return None` 出口
- `auth.py:203-215` require_auth/require_admin 语义分离（注释明写）
- `_shared.py:85-118` `_looks_like_jwt`（只判 3 段）/ `_is_global_api_key_auth`（master key 独立判别）
- `entry_service.py:89-104` can_read_entry 首行 `if entry.is_public or is_admin: return True`
- `entry_service.py:978-1030` delete_entry：`allow_local` → `delete_entry_by_api_key` **完全跳过 owner 检查**
- `models.py:266-308` ApiKey 九字段全为标识/时间，无 scope；`models.py:369-404` EntryShare 六项 Grant 特征
- `main.py:25` FRONTEND_ROUTES 硬编码；`main.py:66-71` `_is_frontend_route`；`main.py:536-560` 两个 catch-all 在 `_setup_static_files:562` 之前；`main.py:599-624` catch-all 内 `_prefers_json` 分支
- `main.py:314-386` api_key_auth 中间件：放行面写死（不含 `.well-known`），`pv_` 硬编码字面量在 `:345`/`:351`
- `main.py:435-444` 10 个 router include，全部在 catch-all 之前
- `config.py:150-199` PeekServer（api_key/cors/rate_limit）；`config.py:278-350` PeekAuth（secret_key/token_expire_days=7）
- `config.py:436-440` 设任一 `PEEKVIEW_AUTH__*` 即跳过 debug 的 captcha 关闭默认值（坑）
- `router.ts` 11 条路由，无 /login，`/:slug` 在 `/:pathMatch(.*)*` 之前
- `SettingsView.vue:60-95` validTabs 四值 + desktop-only / mobile-stacked 双套渲染（含 `data-testid="tab-${key}"` 与 `settings-page`）
- `server.ts:98-118` authenticate 只认 `pv_` 前缀；`client.ts:39/136` 原样转发；`client.ts:222` 无凭证出站
- `DESIGN.md`：BaseButton 四变体 / BaseBadge / ConfirmDialog(alertdialog) / Settings 桌面横向 tabs + 移动堆叠 sections / breakpoints 640/1024 / touch 44px / 对比度 4.5:1

## [grep-evidence] 影响面梳理的客观证据（本轮实测，非引用 P1）
- L4 散写实测 **13 行 / 5 文件**：apikey_service.py:143、entry_service.py:97/424/806/808/813/1010/1017、team_service.py:86、share_service.py:51/129/169、api/entries.py:392（另 api/files.py:506-518 复合条件块、api/entries.py:47 `_share_cookie_allowed_for_user`）
- `get_current_user` 消费点实测 **11 处**（entries.py:105/174/224/408/466/539、files.py:191/232/311/473(直接调用)/669）—— 与 P1 的 16 处口径不同（P1 含 require_auth 链与 docstring）；**P2 采用 11 个 Provider 消费点 + require_auth 链**
- API 操作实测 `app.openapi()` = **58**（与 P1 §5.1 完全一致，逐条已列）
- `share_service.create_share:51/129/169` 均 `if not is_admin and entry.owner_id != current_user_id`（无 scope 概念）
- `apikey_service.verify_api_key:167-207`：返回 `(User, ApiKey)`，**调用方丢弃 ApiKey 对象**（`auth.py:184` `user, _api_key_obj = ...`）→ L2 信息已存在但被丢弃
- `share_service.verify_share_token:188-231` 每次验证 `view_count+1`（有状态）→ Grant 同构
- 测试耦合：`tests/test_share_team.py:74-99` **断言 admin 可为非自己 team entry 建 share（201）** → Q16 裁决若"admin 完全等同普通用户"该测试会红，须设计兼容
- authlib `AuthorizationServer` 实测有 `register_grant` / `save_token` / `generate_token` / `register_token_generator` / `create_authorization_response` / `create_token_response` → **自定义 grant + 有状态 token 均为官方扩展点**，不需 fork

## [minimal_validation-3] Q16 admin 旁路的量化（不是推测）
admin(carol, 非 t1 成员) 对 bob 的 team entry 全操作实测：
- GET read 200 / GET download 200 / PATCH write 200 / POST share 201 / **DELETE 200 且 owner 复读 404（真删）**
对照 alice(member 非 owner)：read 200 / write 200 / share 201（成员可写可分享，但 delete 被 owner 检查挡）
⇒ 现状 admin 对**任意资源**是无条件旁路（read+write+delete+share 全部），这与 8.3-I3「L4 不被 L2 短路」**只在不含 admin 时自洽**。
⇒ Q16 裁决方向：admin **不是** L2 短路项，而是 **L3 的最高位**（在合取式中作为 `UserPerm` 的一个因子：`UserPerm = is_admin OR owner OR team_member OR public`）。
  即：把 admin 从 `if entry.is_public or is_admin: return True`（L4 短路）**改为 L3 因子**，同时 **L4 仍必须被求值**（team 规则要求成员 → admin 非成员应被拒）。
  ⚠️ 该裁决会让 `tests/test_share_team.py:74-99`（断言 admin 可为非自己 team entry 建 share=201）**变红**，须在 P3 同步更新该测试为「admin 非成员 → 404」—— 这是**有意的行为变更**（BDD-32 要求），必须在 P4 登记。

## [Q1-Q16 裁决草案]（正式版写入 P2-design.md §2）
Q1 显式 typ 判别（jwt/pv/share/oauth_at），失败即匿名不降级 —— MV-E 证明现状"失败不降级"已成立，补 typ 是为消除歧义
Q2 有状态校验（每请求查 as_token 行）—— MV-G 度量证明同量级；多实例靠 SQLite 单文件天然一致，不做缓存
Q3 EntryShare **判为 Grant 的既有实例，但本次不泛化其表结构**（加只读视图/映射不改行为）——避免双语义漂移又不改既有行为
Q4 保留现状 + 显式记风险 + 提供可选只读 Key 限定（D4 边界内）
Q5 四场景：本机/局域网 → pv_ 或 OAuth；远程/第三方托管 → OAuth（PKCE）。stdio 不引入（BDD-37）
Q6 token exchange：MCP 作独立 RS 换取下游 access token（BDD-34），不复用客户端 token
Q7 Python: authlib rfc6749 核心 + 自写 Starlette 适配层（165 行等价物）；Node: 用 MCP SDK 1.29.0 的 client/auth（OAuthClientProvider），**不自建 AS**
Q8 双提交 Cookie + Origin 校验（不引入 session token 存储）
Q9 access 1h / refresh 30d 滑动 + 轮换 + 撤销即失效（成对）
Q10 实例级：启用开关/client 注册策略/scope 白名单；用户级：授权列表与撤销
Q11 零迁移（新增表，不改既有表），pv_ 不动；旧 Token 不适用（首次引入）
Q12 L1=auth.py / L2=as 模块 / L3=user_service+is_admin / L4=统一 access_decision 单入口
Q13 以 **58 API 为基准**，推出 4 类粗粒度（read/write/admin/share）
Q14 **判它属 Grant 类 + 给它 I2 豁免**（理由：其"scope"由 entry_id 单一资源天然表达，非"信息缺失"）+ 显式登记
Q15 不纳入范围（登记"已知不改"+ 理由 + S2 L4 统一化覆盖 delete_entry 路径）
Q16 admin = L3 最高位因子，**不短路 L4**（见上方量化证据）

## [minimal_validation-4] BDD-28 双分支闭合（P1-review WARNING-新4 的裁决依据）✅实测
P1-review 指出 BDD-28 尾句两分支互斥（NO ACTION + FK ON ⇒ DELETE 直接被 IntegrityError 阻塞，"应用层给明确错误"不成立）。
实测对照（内存 sqlite）：
| 方案 | `PRAGMA foreign_key_list` | `DELETE FROM users` | AS 行是否留存 |
|---|---|---|---|
| AS 表**建 FK** 指向 users（NO ACTION） | `[(0,0,users,user_id,id,NO

## [minimal_validation-4] BDD-28 双分支闭合（P1-review WARNING-新4 的裁决依据）—— 实测

P1-review 指出 BDD-28 尾句两分支互斥（NO ACTION + FK ON ⇒ DELETE 直接被 IntegrityError 阻塞，"应用层给明确错误"不成立）。
实测对照（内存 sqlite）：

| 方案 | `PRAGMA foreign_key_list` | `DELETE FROM users` | AS 行是否留存 |
|---|---|---|---|
| AS 表**建 FK** 指向 users（NO ACTION） | `[(0,0,'users','user_id','id','NO ACTION','NO ACTION','NONE')]` | **被 FOREIGN KEY constraint failed 阻塞** | 留存，但用户根本没删掉 ⇒ 尾句"应用层明确错误"不成立 |
| AS 表**不建 FK**，`user_id` 为普通 INTEGER 列 | `[]`（空集） | **成功** | **留存** ✅ |

⇒ **裁决：AS 状态表（client/grant/token）的 `user_id` 列建为普通整数列，不建外键。**
  同时满足 BDD-28 外层断言（"指向 users 的外键中 on_delete 均 ≠ CASCADE" —— 空集逻辑上成立）与实删断言（行仍在），
  **且天然满足 D1 含义 3「状态可分离、未来可拆库」**（无跨表 FK 即无同库耦合）。
  代价：用户删除后 AS 行成为孤儿 → 由应用层"resolver 找不到 user ⇒ 明确 401/403"兜底（这正是 BDD-28 尾句要的"明确错误"）。

## [minimal_validation-5] 前端 E2E 基础设施实况

- `frontend-v3/e2e/` **46 spec**，无 auth/oauth 类（最接近 `t079-auth-consistency.spec.ts`）
- `playwright.config.ts`：`webServer` **刻意留空**（注释明写防 vite 代理到 :8080 生产）；`baseURL=BASE_URL||:8888`；2 project（Desktop Chrome / Mobile Chrome/Pixel 5）→ **天然覆盖 BDD-41 双视口**
- `scripts/run-e2e-tests.sh:78` 支持 `E2E_SPEC` 单 spec 选择 + `E2E_TIMEOUT` 默认 600s
- `make debug-test` 含前置安全体检（`scripts/e2e-safety-check.sh`，检查 :8080 生产隔离）

⇒ gate_commands 的 `P5_e2e` 写成 `E2E_SPEC=e2e/<本次新增 spec>.spec.ts make debug-test` 形态（引用 Makefile target + 只跑本任务 spec），
  并声明 `P5_e2e_timeout_seconds: 900`。

## [produce] P2-design.md 已产出（846+ 行）

- 结构：§0 回答映射 / §1 影响面梳理三节+候选方案 / §2 Q1–Q16 全裁决 / §3 gate_commands / §4 files_to_read + UI 稳定测试标识 / §5 env_constraints+minimal_validation / §6 完成标志 9 条 / §7 [SCOPE+] + D1/D4/8.3 一致性 / `## UI 设计` 四类 checklist / §8 批次设计
- frontmatter：candidate_count=3 / packages=[peekview,mcp_server,frontend-v3,docs] / domains=[backend,frontend,mcp,security] / ui_affected=true / ui_design 三维 covered / dispatch_plan 14 批
- 候选方案：A 压缩式统一（选定）/ B 分层保留 / C Node 侧 AS（被 D1 含义 2 排除，但留下 MCP SDK client/auth 可用结论）

## [gate] 门槛自查 7 项实测
1. `check-frontmatter.py P2-design.md` → **exit 0** ✅
2. `check-gate.py P2 <task_dir>` → **exit 1**，唯一报错 "P2-review.md 不存在"（**预期**，未造 review 文件）；临时副本带 approved review → **exit 2**（P2 通过码）✅
3. frontmatter 四字段：candidate_count=3(≥2) / packages / domains / ui_affected=true 齐全，且与 P1 逐项一致 ✅
4. 正文含「权衡」(2 次) 与「选择理由」(1 次)，`agate_common.has_keyword` 两种 kind 均 True ✅
5. `## UI 设计` 节存在；`渲染形态:` = layout（与 P1 ui_render_shape 一致）；`适用维度:` = 布局结构/交互行为/视觉呈现；布局/交互/视觉 三类 checklist 齐全 + 渲染正确性/动效时序声明"维度不适用" ✅
6. Q1–Q16 全部有 `### Qn` 独立裁决段，"待定" 出现次数 = **0** ✅
7. `gate_commands` 由 `agate-md-field-set-gate-commands.py` 写入（exit 0）；`P5_e2e` + `P5_e2e_timeout_seconds` 已声明；无 `P3_xxx`；全部 key 引用 Makefile target ✅

## [self-check] 一致性问题与修正（记录以便复核）
- 初次 `dispatch_plan` 批产出文件数 9 个 > 粒度基准（≤3/批）→ **重做为 14 批**，并同步重写 §8 批次表与 §4 files_to_read 的批标签
- 正文曾出现 `packages:` / `ui_affected:` 字面（触发 check-gate 对账 WARNING）→ 改写为「受影响包」「UI 受影响为真」→ 对账 0 mismatch
- `P3` 初写 `cd backend && .venv/bin/python -m pytest ...` → gate WARNING 说 `cd` 不存在 → 改为 Makefile target `make test-quick`
- 引用 §2.13/§5/§6 的不存在小节号 → 校正为 Q13 / minimal_validation 块 / Q11+§6

[PROD_NOT_TOUCHED]

## [correct] P2 定稿修正：撤回 [SCOPE+] 1（我的推演错误）

主 Agent 反证 + 本轮独立实测确认：**「BDD-2 与 L4 统一化冲突」不成立**。

### 独立复核（不照抄主 Agent 结论）
1. **代码结构实测**（`entry_service.py` 共 **1455 行**）：`:993 if allow_local: return self.delete_entry_by_api_key(slug)` 是函数**首部早退**；
   `:997 is_api_key_auth` 早退、`:1001 current_user_id is None` 早退；三处 L4 检查在 `:1010/1015/1017`——**晚于全部早退**。
   ⇒ 匿名/过期/错签名在 `:993` 即 return，**执行不到** `:1010/1015/1017`。
2. **行为实测**（`.agate-tmp/p2-arch/probe_allolocal_order.py`，模拟"改造后"：三处 L4 替换为**无条件拒绝的极严 decide**，`:993` 逐字保留）：
   | 用例 | 设定 | 结果 |
   |---|---|---|
   | ① 真实 `allow_local=True` | 现状基线 | 真删成功 |
   | ② 真实 `allow_local=False` 匿名 | 现状基线 | NotFoundError，未删 |
   | ③ **模拟改造后** `allow_local=True` | 关键 | **真删成功**（= 旁路不受统一化影响）|
   | ④ **模拟改造后** `allow_local=False` 匿名 | 关键 | NotFoundError（= 改造后 L4 确实拒匿名）|
   ⇒ ③≡① 而 ④ 被拒，**直接证明早退在 L4 之前**。反证成立。

### ⚠️ 但主 Agent 引用的行号与实测不符（一并报告，不影响结论）
- `:839` 实测是 `entry.archived_at = None`；`:1409` 是 `select(File).where(...)`；**`:1616` 超出文件总行数 1455**
- 正确行号：`allow_local` 早退 = **`:993`**；visibility check = **`:1010`**；ownership checks = **`:1015` / `:1017`**
- 结论不变（早退在 L4 之前），但**行号引用需按上述更正**——我文档里一直用的是 `:993`/`:1010`/`:1015`/`:1017`，无需改

### 已改 4 处（行号为改后实测）
| # | 位置 | 改动 |
|---|---|---|
| 1 | §7.1（现 :652-682）| 标题 `[SCOPE+]` → **`[已撤回]`**；整节重写为「已核实为非冲突」+ 行号表 + 5 用例实测表 + **错误根因登记**（只读 :1010/1015/1017 三行未读函数首部就推控制流顺序）|
| 2 | §2 Q15 第 2 条（:516 附近）| 「旁路效果届时被**自然收敛**」→ 「**这不收敛旁路**：早退在 `:993`，匿名请求走不到 `decide`；`decide` 只作用于已解析主体的请求」+ 实测指向 |
| 3 | §2 Q15 副效应段（:521）| 原「200 会变成 404，与 BDD-2 直接冲突」→ 「**无副效应，原推断已撤回**；delete 列 3 格仍 200；**BDD-2 与 P1 均不改**」|
| 4 | §1.3 R10 + §7 节首 + §7.2 + b14 files_to_read | R10 改「已核实为非冲突 + 无需缓解」；§7 标题去掉 `[SCOPE+]` 并声明「当前无未裁决 SCOPE+」；§7.2 标注**主 Agent 已采纳**（BDD-29 表由 P4/b2 交付）；b14 行去掉「SCOPE+ 后须重钉期望值」|

### 未改（按主 Agent 指令）
- **`P1-requirements.md` 一字未动**（BDD-2 原文已自行处理双配置 + 旁路口径，无需增补）
- **D1 / D4 / 8.3 未推翻**；Q14 / Q16 / MCP SDK 口径更正三条已被采纳，无需改

[PROD_NOT_TOUCHED]

---

## 修复轮 r2（第 2 轮）— 两个评审 7 条阻塞项修复

> 输入：`P2-review-eng.md`（B1/B2/B3 + N1–N4）、`P2-review-design.md`（B-1/B-2/B-3a/B-3b + 11 WARNING）、
> `P2-dispatch-context-architect-r2.md`（7 条阻塞清单 + 不得推翻 10 条）。
> 修订对象：`P2-design.md` md5 `aacb42be2e95983b0b9383e15b73a480` / 869 行 / 93576 B。
> `[PROD_NOT_TOUCHED]` 本轮全部实测在 `.agate-tmp/p2-arch-r2/` 内完成，未触碰 `:8080` / `~/.peekview/` / pipx。

### 源码事实复核（修 B1/B2/B-1/B-2/B-3a/B-3b 前必读，逐条实测）

| # | 断言 | 实测方式 | 结果 |
|---|---|---|---|
| F1 | `FRONTEND_ROUTES` 现值 | `grep -n FRONTEND_ROUTES backend/peekview/main.py` | `:25` = `frozenset({"", "explore", "settings/apikeys", "login"})` —— **无 `settings`**，B-2 成立 |
| F2 | router 注册 / catch-all 行号 | `grep -n include_router\|_setup_static_files\|serve_spa_catchall main.py` | 10 个 `include_router` 在 `:435-444`；`_setup_static_files(app)` 在 `:563`；`serve_spa_catchall` 定义在 `:599`（原设计写 `:562`/`:563`，实际 `:563` 调用 ✓、catch-all `:599`） |
| F3 | catch-all 的两条分支 | 读 `main.py:599-620` | `:611` `if not _is_frontend_route(path) and _prefers_json(accept)` → `resolve_entry_raw`；非白名单 + 非 json → 返回 index.html 且 `_slug_exists` 时注入 Link |
| F4 | `ConfirmDialog.vue` 是否有 Escape 处理 | `grep -n "keydown\|Escape\|escape" ConfirmDialog.vue` | **零命中**（exit 1）。文件 134 行，只有 `watch(visible)` → `cancelBtn.focus()`。⇒ 设计的 Escape 断言与源码相反，B-3a 成立 |
| F5 | `ConfirmDialog` 消费点数 | `grep -rln ConfirmDialog frontend-v3/src --include=*.vue` | **8 个**（VisibilityMenu / EntryDetailDialogs / ApiKeySettingsTab / UserManagerTab / TeamsView / StarManageView / EntryListView / ApiKeyListView）—— 与 design-review 的「影响 8 个消费点」一致 |
| F6 | `--content-max` token 是否存在 | `grep -rn content-max frontend-v3/src --include=*.css --include=*.vue` | **零命中** ⇒ design-review W-2 成立（该 token 不存在） |
| F7 | `BaseButton` 高度 | 读 `BaseButton.vue:72-79` | `.btn-default { height: 40px }` / `.btn-small { height: 34px }` ⇒ 均 < 44px，design-review W-10 的冲突成立 |
| F8 | `PeekOAuth` 配置类是否存在 | `grep -n "class Peek" backend/peekview/config.py` | 只有 `PeekLimits/PeekStorage/PeekServer/PeekCleanup/PeekLogging/PeekRemote/PeekAuth/PeekDiagram/PeekMetrics/PeekConfig` —— **无 `PeekOAuth`**（本任务要新建，符合设计）；`client_registration` 在 `config.py` **零命中** ⇒ 设计文中的「默认 `disabled`」是**设计拟新增字段的拟取值**，不是既有配置 |
| F9 | `seed-debug.py` 是否造 OAuth client/grant | `grep -nE "oauth\|grant\|授权" scripts/seed-debug.py` | **零命中**；脚本机制 = 走 HTTP API（`POST /api/v1/auth/login|register`、`POST /api/v1/entries`），不是直连 DB —— B-3b 的「seed 造 client」须新增 HTTP 侧能力或直连 DB |
| F10 | `settings` 是否被 entry slug 占用 | 读 `models.py:26-57` 的 slug 规则 + `scripts/seed-data/` 24 个子目录的 `meta.json` | slug 正则 `^[a-z0-9_-]+$`（**允许 `settings`**）；24 个 seed 目录的 `meta.json` **均未指定 slug**（`slug=None` ⇒ 随机 6 字符）⇒ 无内建 slug 冲突。但 `create_entry` 对自定义 slug **无保留字守卫**（`entry_service.py:229-236` 只校验正则与长度）⇒ 用户**可以**手工建 slug=`settings` 的 entry，加了白名单后该短链会失效。**结论：加 `settings` 进白名单是净收益（修复既有缺陷），但须登记该冲突风险 + 给出缓解** |
| F11 | 14 批 `tests_filter` 引用的测试文件逐个存在性 | 对 `backend/tests/` 逐文件 `[ -f ]` 检测 | **14 批共 21 个不同文件**：15 个已存在、**6 个待 P3/P4 创建**（`test_tpv0107_credential.py` / `_grant_protocol.py` / `_access_decision.py` / `_fitness.py` / `_oauth_as.py` / `_oauth_lifecycle.py` / `_csrf.py` / `_wellknown.py` —— 实为 8 个）+ **1 个不存在且不该存在**（`test_files_api.py`，B3 病灶）。明细见下方 B3 修复记录 |

### B2（已修，最高优先级）— `UserPermission` 形式化重写 + 7 场景实跑验收

**修复动作**：
1. §2 Q16 的 `UserPermission` 从「`is_active ∧ is_admin`」改为**账户能力门槛 + 授权域**两层表达（`Authority(ok, scope, user_id)`）：`is_admin` 从**必要条件**改为**只影响授权域（ALL vs SELF）**，`ok` 只看 `is_active`；匿名分支从 L3 移出到 L2/L4。
2. §1.1:79 那份**第二处** `user_permission`（`is_active AND (is_admin OR is_public)`）**删除**，改为只声明函数签名 + 指向 Q16（全文只剩一处形式化定义）。
3. §2 Q16 的 `ResourcePolicy` 也同步重写（见下方「必须一并修的第二处矛盾」）。

**验收证据（自己实现新形式化 + 实跑）**：脚本 `.agate-tmp/p2-arch-r2/b2_l3_scenarios.py`，逐字实现修订后的 L3/L2/L4 与 `decide()`，跑 **21 个场景**（P1 硬性 7 条 + 14 条扩展）。结果：**21/21 全部符合，P1 硬性 7 场景 7/7 全绿**（exit 0）。结果表已写入 `P2-design.md` §2 Q16。

**B2 修复时发现的第二处矛盾（必须在同一处一并修）**：eng-review 建议的 L3 修法本身正确，但若**只改 L3、保留原 L4**（`team_id IS NULL ∨ user ∈ team ∨ owner == user ∨ is_public`），会引入**新漏洞**——L4 的 `team_id IS NULL` 项对**任何**用户短路为 true，而 L3 已不区分 admin ⇒ 普通用户可读他人私有 entry。我用对照脚本 `.agate-tmp/p2-arch-r2/b2_review_formula_check.py` 实测证实：该组合下 **S4（匿名读私有）与 S12（普通用户读他人私有）两场景不符期望**。故修订方案把 `is_admin` 的语义从 L3 的 `ok` 移到 L3 输出的**授权域 `scope: ALL`**，由 L4 的 `(scope == "ALL" ∧ team_id is None)` 项承接 —— 这样既保住「admin 是 L3 因子、不是 L4 旁路」（L4 不含 `is_admin` 字样），又保住 I3（admin 不能替代团队规则），且不放宽普通用户。已在 progress 与设计正文登记该判断理由。

### B2 落盘位置（自查用）

- §1.1 M2 表格：`user_permission.py` 行改为 `-> Authority` + 「本文件是全文唯一 L3 定义处，不在此重复」指针；`credential_limit.py` 行改为引用 Q4 归一表；`resource_policy.py` 行改形参 `(resource, authority, credential)` + 「L4 内不出现 `is_admin`」
- §2 Q16：形式化块整体重写（L3 四分支 + L2 + L4）；新增「三条关键设计点」表；新增「Q16 修订记录（r2）」5 行对照表；新增「B2 验收证据」21 行结果表 + 「为什么不是照抄评审公式」段
- §6 完成标志：将新增一条 `grep is_admin resource_policy.py` = 0 命中（见后续 B3/N4 段落一并写入）

### B1（已修）— `scopes` NULL 语义统一 + 按 kind 归一表

**修复动作**：
1. §2 Q4 新增「Q4 补充（r2 修订）」整节：先写清矛盾（判定侧「缺失→False」vs 存储侧「NULL=全权」，而存量 `pv_` 加列后即 NULL ⇒ 违 BDD-38/BDD-11），再给**按 kind 的归一表**（5 行：SESSION_JWT / MASTER_KEY / API_KEY / OAUTH_ACCESS_TOKEN / SHARE_TOKEN·SHARE_COOKIE），明确每类的 `scopes` **来源**与**该 kind 的 None 含义**与**归一结果**。
2. 归一表显式回答 eng-review 的 ①②③：`None`（未设置/兼容）与 `frozenset()`（显式空 = 全拒）**分开**；SESSION_JWT/MASTER_KEY 的 scopes 来源 = `resolve_principal()` 赋 `ALL_SCOPES` 常量（不是列）；`credential_limit` 只有一条路径 = 先 `normalize_scopes(credential)` 再判 None。
3. 全文统一 6 处表述：§1.1:80（L2 行）、§1.1:111（ApiKey.scopes 行）、§2 Q4、§2 Q11（迁移表）、§2 Q16（`CredentialLimit` 形式化）、§7.3（I2 一致性声明）—— 判定侧一律改为 `normalize_scopes(credential) is None`，存储侧一律标注「**列** `NULL` = 全权」以与「归一后 `None`」区分。
4. §7.3 的 I2 行追加「`ApiKey` 的列 `NULL` → `ALL_SCOPES`（D4 兼容，**非 I2 作用域**）」，把两套规则的作用域写明。

**验收证据**：脚本 `.agate-tmp/p2-arch-r2/b1_scopes_matrix.py`，逐字实现归一表 + 17 条矩阵 → **17/17 符合，exit 0**。关键：存量 `pv_`(NULL) 读/写/删均放行；OAuth `None` 与 `∅` 均拒；`API_KEY` 的 `""` 拒而 `NULL` 放行。结果已写入设计 §2 Q4 补充。

### B3（已修）— b5 的 `tests_filter` 指向不存在的文件

**修复动作**：
1. `dispatch_plan.batches[4]`（b5）的 `tests_filter` 从
   `tests/test_files_api.py tests/test_share_security.py tests/test_share_team.py`
   改为
   `tests/test_file_service.py tests/test_entry_file_order.py tests/test_raw_api.py tests/test_share_access.py tests/test_share_security.py`
2. §8 新增「`tests_filter` 引用文件的存在性（r2 逐个实测）」小节：14 批共 **18 个不同 backend 测试文件**，逐个 `[ -f ]` 实测 → **9 个已存在**（其 filter 实跑全部 exit 0）、**8 个待 P3 创建**（`test_tpv0107_*.py`，符合"测试与实现同批创建"约定）、**1 个原病灶已移除**（`test_files_api.py`）。
3. §8 新增「b5 的 `tests_filter` 修订记录」4 行对照表（问题 / 覆盖面 / 顺带解决 N2 一半）。
4. §8 新增「跨批共享测试文件的 owner」表（回应 N2）：`test_share_team.py` owner=b4（b5 已移除）、`test_team_visibility.py` owner=b6（b4 只读跑）、`test_share_security.py` owner=b5。附执行约定（b4 后确认 admin 用例已更新；b6 后复跑 b4 filter 回归）。

**验收证据（实跑）**：
- 新 b5 filter → `pytest tests/test_file_service.py tests/test_entry_file_order.py tests/test_raw_api.py tests/test_share_access.py tests/test_share_security.py -q` → **exit 0**（70 项全绿），**非 exit 4**
- 其余已存在的既有 filter 逐个实跑：b4（`test_entry_lifecycle+test_share_team+test_team_visibility`）exit 0 / b6（`test_team_visibility+test_apikey+test_admin_perm`）exit 0 / b9（`test_migration`）exit 0 / b10 的 `test_content_negotiation` exit 0 / b1 的 `test_t082_dedup` exit 0
- 候选替换文件逐个 `--co` 实测可收集：test_file_service(32) / test_entry_file_order(4) / test_raw_api(13) / test_share_access(13) / test_share_security(6) / test_share_cookie(7) / test_share_lifecycle(6) / test_share_create(10) / test_share_list(4) / test_share_revoke(4) / test_raw_share_purify(7)

### B-1（已修）— `/oauth/authorize` 双重归属未决策

**修复动作**：UI 设计节新增「### 路由归属决策」整节，内含 B-1 小节，逐条满足评审要求：
1. **哪些 URL 归 AS、哪些归 SPA**：4 行归属表钉死——`GET /oauth/authorize` → **SPA 壳**（已登记白名单，返回 index.html）；`GET /api/v1/oauth/consent-context` → **AS**（校验 + 建 pending 行 + 返 csrf_token）；`POST /api/v1/oauth/authorize/consent` → **AS**；`/oauth/token`·`/oauth/revoke`·`/.well-known/*` → **AS**。**关键消歧手段**：AS 路由全挂 `/api/v1/oauth/*`，与 SPA 的 `/oauth/authorize` **路径不重叠** ⇒ 一个路径只有一个主人。
2. **`FRONTEND_ROUTES` 最终内容（精确）**：`{"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"}`（M4 表格行也已改为这一行）。
3. **前端如何取得 pending 上下文与 csrf_token**：`GET /api/v1/oauth/consent-context` 返回 JSON `{client_name, client_id, scopes[], csrf_token, expires_at}`；提交时放 `X-CSRF-Token` 头；pending 行只存 HMAC hash。**明确排除** `<script>` 注入（CSP 拒内联）与 URL fragment。
4. **`getConsentContext()` 与 `GET /oauth/authorize` 的关系（两个端点，不是同一个）**：前者 = XHR 调 `/api/v1/oauth/consent-context`；后者 = 浏览器导航的页面 URL。
5. **三候选权衡表 A/B/C + 选择理由**：选 A（SPA 壳 + 前端 fetch）。排除 B（= 第二前端 + CSP 内联冲突）、排除 C（多一个路由 + 多一套 one-time token 生命周期）。并写明「为什么选 A 不选同样干净的 C」——用确定的实现复杂度下降换不可感知的 2 RTT。

**机制实证**（`.agate-tmp/p2-arch-r2/b1b2_routing_probe.py`，隔离实例 + ASGITransport，`[PROD_NOT_TOUCHED]`）：
- 现状 `FRONTEND_ROUTES` = `['', 'explore', 'login', 'settings/apikeys']`
- catch-all `/{path:path}` 的 routes index = **20**
- **测试①** 把 `/oauth/authorize` 插到 index 20（catch-all 之前）→ **双 Accept 均 200 application/json**（AS 接管，catch-all 未吃）
- **测试②（反向对照）** 注册在 catch-all 之后（index 21）→ `application/json` = 404 Entry not found、`*/*` = 200 text/html（被 catch-all 处理）⇒ **注册顺序是唯一决定因素，设计据此要求 AS 路由在 `:435-444` 的 include_router 区内注册**
- **重要自我纠正**：我第一版探针把 AS 路由注册在 `create_app()` 返回**之后**，实测仍被 catch-all 吃掉（404/text/html）——说明"只要在 `:444` 前注册就优先"这句话的**实际含义是必须在 `create_app` 内部插到 catch-all 之前**，不是"后加也行"。已在设计中写明该约束。

### B-2（已修）— `/settings` 未登记 `FRONTEND_ROUTES`，BDD-43 必 FAIL

**修复动作**：同一「路由归属决策」节内的 B-2 小节：
1. **现状实测表**（4 条路径 × 2 Accept）：`/settings` + `application/json` = **404 `{"code":"NOT_FOUND","message":"Entry not found: settings"}`**，`*/*` = 200 html（假绿）⇒ 复现评审结论。
2. **裁决：把 `settings` 加进白名单**。实测加入后双 Accept **均 200 text/html** ⇒ BDD-43 两半都可过。
3. **写明这是既有缺陷的修复**（不是本任务引入）：白名单里只有 `settings/apikeys`，`router.ts:28-30` 现为 redirect ⇒ `/settings` 从未登记。
4. **对既有 `/{slug}` 解析的影响评估 + 判断依据**：加入后 `main.py:611`（`resolve_entry_raw`）与 `:619`（`_slug_exists` 注入）对 `settings` 都不再执行。风险 = slug 恰为 `settings` 的 entry 短链失效。实测依据：① slug 正则 `^[a-z0-9_-]+$` **允许** `settings`；② `create_entry` 对自定义 slug **无保留字守卫**（只校验正则/长度）⇒ 理论可建；③ 但自动 slug 是随机 6 字符、`seed-data/` 24 个 meta.json **全部无 slug**、全仓 `grep slug="settings"` **零命中** ⇒ **实际冲突面为零**。
5. **缓解措施**：P4 同批为 `create_entry` 的自定义 slug 加**保留字守卫**（拒绝 `FRONTEND_ROUTES ∪ {"api","users","health"}`），闭合"用户可建出遮蔽前端路由的 slug"这个既有隐患。
6. **不选评审候选 B/C 的理由**已写明。**`[SCOPE+]` 判定：不新增**——BDD-43 原文「这两个路由」已含已授权应用页，登记 `settings` 属满足基线而非扩边；我在设计中明确不采纳评审"候选 A 需 `[SCOPE+]`"的标注，并给出依据（P1 §3.11 BDD-43 的 Given 原文点名了"已授权应用页路由已注册"）。

### B-3a（已修）— 授权确认页状态覆盖不足 + Escape 断言与源码相反

**修复动作 1：七态表**（UI 设计 · 交互 checklist 内新增「#### 授权确认页状态表」）
7 行各含 **触发条件 / 呈现（文案+可操作项）/ 出口 / `data-testid`**：
1. 未登录 → 不渲染同意按钮 + 「去登录」走既有 LoginDialog，登录后就地重取上下文
2. client 无效 / redirect_uri 不合法 → 错误页，**不跳转** redirect_uri（不合法时跳转即开放重定向）
3. scope 超出可授予范围 → 禁止把 Q13 的「不可授予·账户/禁止」组渲染成可勾选项
4. 已授权过 → 不报错，顶部提示条 + **复用既有 grant 行**（保 BDD-40 的「2 条记录」计数）
5. 上下文加载中 → 骨架，不渲染按钮
6. 上下文加载失败 → 错误页 + 重试按钮（文案按 `DESIGN.md:314`「描述发生了什么 + 该做什么」）
7. 同意/拒绝 in-flight + 成功去向 → 两按钮同时 disabled + spinner；跳转**用服务端返回的 `redirect_to`** 不自拼

附加：**`data-consent-state` 根属性作为唯一状态断言锚点**（避免用"按钮是否存在"反推状态的脆弱写法）；补了 3 个缺失 testid（`authorized-apps-retry` / `oauth-consent-login` / `oauth-consent-retry` / `oauth-consent-existing-notice` / `oauth-consent-forbidden-scopes` / `oauth-consent-back` / `oauth-consent-submit-error`）。

**修复动作 2：Escape 断言**（新增「#### 可访问性事实修正」小节）
- 实测确认：`ConfirmDialog.vue`（134 行）`grep -n "keydown\|Escape\|escape"` **零命中**；全仓唯一 Escape 处理在 `LoginDialog.vue:10` ⇒ 原设计的「Escape 关闭」是**事实性错误**。
- **处置（选定"新增 Escape 处理"而非改口）**：落点 `ConfirmDialog.vue` 的 `.confirm-dialog` 加 `@keydown.escape="cancel"` + `tabindex="-1"`；**影响面 8 个消费点**（实测 `grep -rln ConfirmDialog`：VisibilityMenu / EntryDetailDialogs / ApiKeySettingsTab / UserManagerTab / TeamsView / StarManageView / EntryListView / ApiKeyListView）——纯增量、不改 props/emits ⇒ 消费点无需改，但 P5 须跑 `make test-frontend` 确认 1531 项无回归。
- **归属批次 b13**，其 `output` 增 `frontend-v3/src/components/ConfirmDialog.vue`；该文件因此从"不改什么"变为"改什么"，§1.2 已同步（见下）。
- **明确不修**（防 P4 顺手扩大）：`ConfirmDialog` 关闭后不还原焦点、无焦点陷阱——既有缺陷、影响 8 个消费点，属独立任务。
- 顺带修正 `:focus-visible` 的 token 引用：原写 `--c-accent`，实测 `BaseButton.vue:131` 是 `--c-accent-secondary`，已改。

### B-3b（已修）— BDD-44 的 seed 口径不可执行

**修复动作**：UI 设计节新增「#### B-3b：第一个 OAuth client 从哪来」小节：
1. **四环链条逐环决策表**：第 1 环 client → `scripts/seed-debug.py`（扩展现有脚本）；第 2 环 authorize URL → 文档给**完整可粘贴**的 URL 模板（含 PKCE challenge 生成方式）；第 3 环 登录+同意 → 人工浏览器；第 4 环 grant 落库 → AS 真实流程。
2. **选 C+A 组合**（seed 造 client + 文档写明"再在浏览器完成一次授权"），并写明**为什么不单独用候选 A（文档写 SQL INSERT）**：与项目铁律 5「严禁直接用 sqlite3 操作生产库」有张力、且 `oauth_clients` 列由 AS 定义，文档手写 SQL 极易漂移。
3. **seed 造 client 的具体机制（不留模糊）**：实测 `seed-debug.py` 是**纯 HTTP 脚本**（不直连 DB）⇒ 需新增管理员端点 `POST/GET/DELETE /api/v1/admin/oauth/clients`（`require_admin`，落 `oauth/server.py`，随 **b8** 交付），幂等（同 client_id → 200 返回既有）；seed 在 `main()` 末尾用 **alice 的 token**（实测 `api/auth.py:58` 首个注册用户 `is_user_first` ⇒ `is_admin=True`）调用，失败只 WARN 不 exit（与其他 seed 步骤风格一致）。
4. **`client_registration` 配置三值表**（回应评审"配置语义"要求）：`disabled`（默认，零 DCR，`.well-known` 的 `registration_endpoint` **省略**）/ `dynamic`（RFC 7591 DCR，风险明示）/ CIMD（**本任务不实现**，登记为独立需求）。分别写了 debug/生产取值与对 DCR/CIMD 的影响。
5. **BDD-44 可执行性证明**：`make debug-seed`（造 client）→ 文档 URL → 浏览器登录 alice → 同意 → 「设置→已授权应用」看到 1 条 → 撤销可用。

**因本条引入的批次表修订（已同步 `dispatch_plan` + §8 正文）**：
- b14 的 output：`measure-revocation-latency.py` **换成** `scripts/seed-debug.py`（3 个：e2e spec / deployment doc / seed-debug.py）
- 新增 **`b12b-revocation-metrics`**（1 个文件：`scripts/measure-revocation-latency.py`，complexity **low**，无源码依赖）
- b13 的 output：+ `ConfirmDialog.vue`（3 个，B-3a 的 Escape 落点）
- **批数 14 → 15**，`parallel_limit` **14 → 15**；串并行窗口从 3 个变 4 个（新增 "b12b 与任意批"）；**b14 前置增加 b8**（seed 段要调 b8 交付的 admin client 端点）

### N4（已修，dispatch 要求必修）— BDD-4 / BDD-9 缺落点

**BDD-9（安全面，Q1 补充节）**：新增「`at_` OAuth token 的四项校验落点」表——**签名/结构**（有状态：`token_hash` 比对，天然覆盖篡改）、**`exp`**（读库 `oauth_tokens.expires_at` 列优先于 JWT 自带 exp）、**`aud == "peekview-api"`**、**`iss == config.oauth.issuer_url`**（与 `.well-known` 推导同源）。实测依据：现状 `auth.py:132` 的 `jwt.decode` **无 `audience=`/`issuer=` 参数** ⇒ aud/iss 完全未校验，BDD-9 确为真实缺口。
**关键不降级保证**：`at_` 前缀命中后校验失败**必须 401，不得 `return None` 让端点当匿名跑**（其它档失败返回 None 是既有正确行为；`at_` 档因"明确宣称自己是 OAuth token"而必须显式 401）。已要求 `credential.py` 写成显式分支 + P3 五个红灯（四失败变体 + 一正例）+ 一条"无效变体请求公开 entry 不得 200"（BDD-9 字面判据）。

**BDD-4（Q3 补充节）**：新增「六元关系四问表」——User / Credential / Client / Grant / Scope / Resource × 「由谁创建 / 归属谁 / 生命周期由谁终止 / 权限边界」= **24 格全部填满**。含「互不冲突」自查：Grant 是唯一双归属实体但有唯一规则（创建权在 User、指向 Client、终止权在 User+管理员）；Credential 归属 User 而 Client 不归属 User（落地"凭证 ≠ 客户端"）；Scope 无归属（不是持久实体）。落点 `docs/architecture/authz-model.md` 须含该 24 格。

### N1（已修）— §1.2 line 146「自然收敛」残留

改为与 Q15:516 / §7.1 一致的表述：「**这不收敛旁路**（`allow_local` 早退在 `entry_service.py:993`，位于三处 L4 检查 `:1010/1015/1017` **之前** ⇒ 匿名/无凭证请求在 `:993` 就已 `return`，**永远走不到 `decide()`**）」。
同时把 §7.1 教训段里那句"反向推成了'旁路会被自然收敛'"改写为"旁路会随 L4 统一化而收敛"，并注明 r2 已修 §1.2:146 ⇒ **全文 `grep -c "自然收敛"` = 0**（实测）。

#### 门槛自查 10 项（r2 最终实测）

| # | 门槛 | 命令 / 方法 | 实测结果 |
|---|---|---|---|
| 1 | check-frontmatter exit 0 | `check-frontmatter.py P2-design.md` | **exit 0** ✓ |
| 2 | B2 7 场景全绿 | `b2_l3_scenarios.py` | **7/7 全绿**（扩展 21/21）✓ |
| 3 | B3 14 批 tests_filter 文件逐个存在 | 脚本逐个 `[ -f ]` | **9 个已存在全部实跑 exit 0**；8 个 `test_tpv0107_*.py` 待 P3 创建（符合预期，硬缺陷 0）✓ |
| 4 | frontmatter 四字段齐全 | candidate_count=3 / packages 4 项 / domains 4 项 / ui_affected: true | **齐全** ✓ |
| 5 | 正文含「权衡」或「选择理由」 | `grep -c` | **6 处** ✓ |
| 6 | `## UI 设计` 节 + layout + 三维度 + 三类 checklist | grep | **节=1 / 渲染形态 `layout` / 布局·交互·视觉三 checklist 齐 / 渲染正确性声明不适用** ✓ |
| 7 | Q1–Q16 全部有答案 | 逐节脚本核 `裁决` | **16/16 全有裁决** ✓ |
| 8 | 副本放 approved 假 review 跑 check-gate → 期望 exit 2 | `check-gate.py P2 .` | **exit 2**（期望 2） ✓；RECONCILE 0 mismatches；假 review 已删除 |
| 9 | 全文只有一处 `user_permission` 定义 | `grep -c 'UserPermission(user, action)  ='` | **1 处**（§1.1 那份已删；Q16 修订记录里的旧式已标【已废弃，勿实现】）✓ |
| 10 | `grep -c "自然收敛"` = 0 | grep | **0** ✓ |

### 环境隔离核验（r2）

`[PROD_NOT_TOUCHED]` — 本轮全部实测均在 `.agate-tmp/p2-arch-r2/` 内完成：

| 核验项 | 方法 | 结果 |
|---|---|---|
| 生产服务 `:8080` / 调试 `:8888` | `ss -ltnp \| grep -E ':8080\|:8888'` | **无监听**（本轮未启动任何服务，全部用 `httpx.ASGITransport` 内存级客户端） |
| 生产数据 `~/.peekview/peekview.db` | `stat -c '%y'` | mtime **2026-11-29 05:25:14**，**早于本轮开始时间 07:22** ⇒ 未被写入 |
| pipx 安装 | 未执行任何 pip/pipx 命令 | 未触碰 |
| 临时目录 | 全部产物落 `.agate-tmp/p2-arch-r2/` | **未使用 `/tmp`**（`ls /tmp/p2-arch-r2` → 不存在） |
| 探针 DB 隔离 | `PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH` 指向 `.agate-tmp/p2-arch-r2/probe/` | 独立 DB（`.agate-tmp/p2-arch-r2/probe/peekview.db`） |
| captcha 坑 | 显式 `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0` + `PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0` | 已设 |

本轮临时产物（**不入库**，均在 `.agate-tmp/`）：
- `b2_l3_scenarios.py`（B2 验收：21 场景，7/7 硬性全绿）
- `b2_review_formula_check.py`（对照实验：证明评审建议公式单独使用会挂 S4/S12）
- `b1_scopes_matrix.py`（B1 验收：17 条矩阵全符合）
- `b1b2_routing_probe.py`（B-1/B-2 机制实证：路由注册顺序 + 双 Accept）

### 未修项（明确登记，非沉默跳过）

评审的 11 条 WARNING 中，以下**部分已修、部分明确不改**：

| WARNING | 状态 |
|---|---|
| W-1 三维度各补 ≥2 候选 | **已修**（UI 设计节新增三维度候选权衡表） |
| W-2 删 `--content-max` | **已修**（改裸值 800px + 删"不引入新变量"声称） |
| W-3 Escape / 焦点归还 / 焦点陷阱 | **Escape 已修**（明确新增，落 b13）；焦点归还/陷阱**明确不改**并登记为独立任务 |
| W-4 元信息对比度 | **已修**（改 `--c-text-secondary`，实测 7.26/5.25 达标） |
| W-5 danger 变体 2.52:1 | **已修**（改用 `secondary` + `--c-error` 文字，7.71 达标；danger 缺陷登记为既有偏离） |
| W-6 溢出断言 / 视口锚定 | **已修**（改 `scrollWidth <= clientWidth`；视口钉 393×727 或显式 390×844，含 360 下限） |
| W-7 testid 作用域列 | **已修**（§4.3 加作用域列 + E2E 定位式） |
| W-8 组件选型（EmptyState/TimeDisplay/BaseBadge/api 返回类型/tab 文案） | **已修**（组件一致性小节逐项裁决；`api/oauth.ts` 返回类型见方案 A 的 JSON 形状） |
| W-9 `DESIGN.md` 行号修正 | **部分修**（`:263`→`:270`、`:281`→`:289`、`:283`→`:290`、`:204`→`:201-202`/`:275`、`:235-243`→`:237-238`、`:106`→`:107` 已改；`:137`→`:138-144` 在 elevation 表述处已改为"复用既有 token"不再引行号） |
| W-10 44px vs BaseButton 34/40px | **已修**（裁决：撤销按钮单独写 `min-height: 44px`，附 6 处既有单点覆盖先例） |
| W-11 撤销失败回滚策略 | **已修**（裁决：悲观更新，含失败态的具体行为） |

**结论：11 条 WARNING 全部有处置结论（无沉默跳过）。**

### 修复轮 r2 最终指纹

| 项 | 值 |
|---|---|
| `P2-design.md` | md5 **`929b5de1214f9095e25e6c474d6eb844`** / **1322 行** / **165557 B** |
| 修订前 | md5 `aacb42be2e95983b0b9383e15b73a480` / 869 行 / 93576 B |
| `P2-progress.md` | 追加至 425 行（**追加，未覆盖**） |
| 门槛 | check-frontmatter **exit 0**；check-gate P2 **exit 2**（RECONCILE 0 mismatches） |

---

## 修复轮 r2 复审后修正（主 Agent 裁决 + 自发现的重大缺陷）

### ① 主 Agent 两条 `[SCOPE+]` 裁决已落盘

- **§7.4 改为「已采纳」**（原「待裁决」），并新增 **5 条约束 C1–C5**：
  - C1 三端点必须 `Depends(require_admin)`（仿 `api/admin.py` **9 处**先例，实测 `:25/33/44/55/67/80/89/98/110`）
  - C2 不计入 Q13 的 58 个业务 API，归「不可授予·禁止 → admin/*」，不被任何 scope 授予
  - C3 不新增 BDD 编号，P1 不改
  - **C4 保留字集合必须"从 `FRONTEND_ROUTES` 派生 + 补静态项"**（`frozenset(FRONTEND_ROUTES) | {"api","users","health"}`），**禁止硬编码第二份列表**——并写明理由：B-1/B-2 的根因正是"同一信息两处独立副本"，硬编码会第三次漏
  - C5 守卫只对**自定义 slug** 生效（`if slug:` 分支内），不误伤 `generate_slug()` 随机值
- **§7 节首状态**更新为「§7.1 撤回 / §7.2 已采纳 / §7.4 已采纳 / §7.5 待裁决」
- **§6 新增两条守护断言**（可机械验证）：
  - **第 17 条**（C1+C2）：`grep -c "Depends(require_admin)" oauth/server.py` = 3；非 admin 调三端点均 **403**；OAuth 禁用实例 `len(app.openapi()["paths"])` 仍为 **58**；`POST` 幂等（201→200，行数不增）
  - **第 18 条**（C4+C5）：**monkeypatch `FRONTEND_ROUTES` 新增临时值 → 该值作为 slug 提交必须被拒**（这是唯一能区分"派生"与"硬编码且当前恰好相等"的判据）；`FRONTEND_ROUTES` 6 项逐项作 slug → 4xx；`api`/`users`/`health` → 4xx；不传 slug 时仍能成功创建（防守卫误拦）

### ② 21 → 24 场景的复核回答（主 Agent 的问 b）

主 Agent 只构造 14 个、我报 21 个，复核结果：**主 Agent 的 14 个全部落在我的 A/B/C/F 类内，结论一致**；我多出的 10 个中判据性最强的 6 条已在 §2 Q16 标明建议补验（S9 存量 pv_、S11 share、S15 I1 有 scope 但不够、S21 admin 写、S22 非 owner 写公开、S23/S24 team 删/下载）。**并主动坦白 2 条低区分度场景**（S2 owner 读自己公开、S14 匿名写公开），给出可复算口径：**判据性 = 22**（24 − S2 − S14），**净新增覆盖 = 20**（再扣 S17/S20）。

### ③ 自发现的重大缺陷：L4 必须按 action 分档（本次最重要的修正）

**发现经过**：主 Agent 要求复核 21 个场景时，我顺手检查"L4 签名去掉 `action` 参数"是否合理，读码发现 `can_read_entry` 允许 team 成员、`delete_entry` 不查 team ⇒ 怀疑 action-dependent，遂写 `l4_action_dependence.py` 在隔离实例实测：

| 资源 | alice（非 owner 的 team 成员） | 实测 |
|---|---|---|
| team entry | read | **200** |
| team entry | download | **200** |
| team entry | **write** | **404** |
| team entry | **delete** | **404** |
| 公开 entry（owner=bob） | read / download | 200 / 200 |
| 公开 entry（owner=bob） | **write** | **404** |

⇒ **`is_public` 与"team 成员"只在 read/download 档成立**；我的 r2 第一版把 `action` 从 `ResourcePolicy` 签名里去掉，**是错的**——单一无参谓词会把"成员可读"错算成"成员可写/可删"，并让任何登录用户能改他人公开 entry。**已修正**：签名改回 `resource_policy(resource, authority, action, credential)`，并按 action 分档（read/download 档含 `is_public`/team 成员；write/delete/share 档只有 owner 与 admin 授权域）。

**为什么这个缺陷比 B2 更隐蔽**：B2（`is_admin` 当必要条件）导致"全拒"，任何读正例都会立刻变红；而 L4 不分档在**读**的正例上全绿，只在"成员写/删"和"非 owner 写公开"上暴露——若没有 S22/S23 这两条，它会静默通过所有 P1 硬性 7 场景。

**连带发现（→ §7.5 `[SCOPE+]`）**：修正 L4 后 **S18（team 成员写）立刻变红**——因为 **P1 表四写的是 200，而实测现状是 404**。这是 P1 基线自身的缺陷（不是本任务引入），已在 §7.5 登记待主 Agent 裁决，并给出三条支持"取实测 404"的依据。

**脚本与场景更新**：`.agate-tmp/p2-arch-r2/b2_l3_scenarios.py` 的 L4 改为分档实现；S18 期望按实测立（404）并标注 P1 冲突；**新增 S22/S23/S24** 三条 L4 分档判据。**24/24 全符合，P1 硬性 7/7 全绿，exit 0。**

### 复审后门槛复验（10 项，全部实测）

| # | 门槛 | 结果 |
|---|---|---|
| 1 | check-frontmatter exit 0 | **exit 0** ✓ |
| 2 | B2 验收 | **P1 硬性 7/7 全绿；扩展 24/24 符合，exit 0** ✓ |
| 3 | B3：15 批 tests_filter 文件逐个存在 | 9 个已存在（实跑 exit 0）+ 8 个待 P3 创建 + E2E 待 b14；**硬缺陷 0** ✓ |
| 4 | frontmatter 四字段 | candidate_count=3 / packages 4 / domains 4 / ui_affected=true ✓ |
| 5 | 「权衡」或「选择理由」 | 6 处 ✓ |
| 6 | `## UI 设计` + layout + 三维度 + 三类 checklist | 齐 ✓ |
| 7 | Q1–Q16 全部有答案 | 16/16 ✓ |
| 8 | 假 review + check-gate | **exit 2**，RECONCILE **0 mismatches**，假 review 已删 ✓ |
| 9 | `user_permission` 定义唯一 | **1 处** ✓ |
| 10 | `自然收敛` = 0 | **0** ✓ |

**新增（本轮）**：`l4_action_dependence.py` 与 B2 脚本的 L4 分档实现均实测 exit 0/1（前者 exit 1 是"确认 action-dependent"的信号，非失败）。
**`[SCOPE+]` 汇总**：§7.1 撤回 / §7.2 已采纳 / **§7.4 已采纳（C1–C5）** / **§7.5 待裁决（新，影响 L4 write 档形态）**。
**P1 未改动**（`git status` 无 P1 变更）；未新增 BDD 编号；D1/D4/8.3 未推翻。

### 修复轮 r2（复审后修正）最终指纹

| 项 | 值 |
|---|---|
| `P2-design.md` | md5 **`8a71c583f02f524b77011143c1a6fc30`** / **1424 行** / **179006 B** |
| `P2-progress.md` | 追加至 **478 行**（追加，未覆盖） |
| `P1-requirements.md` | md5 `4a1f0a8caa7bb69e85972e1bb5cbe473`，mtime **05:56:51**（早于本轮 07:47）⇒ **本轮未改动** |
| dispatch_plan | 15 批 / parallel_limit 15 / 全部 `output` ≤3 |

---

## 定稿轮（主 Agent 裁决 §7.5 之后）

### ① §7.5 已按裁决取实测 404（并引用 P1 的 [BASELINE_CHANGE]）

- 核实主 Agent 的 P1 修改已落盘：`P1-requirements.md:158` = `| | 有效 JWT（A） | 200 | **404 〔BASELINE_CHANGE〕** | 200 | 200 |`；`:162-172` 有完整 `[BASELINE_CHANGE: 2026-11-29，主 Agent 批准]` 说明节。P1 md5 `2cddd6a02bc899f0022bd10c27bfe5ce` / mtime 08:00:39 ⇒ **由主 Agent 修改，本轮 P2 未改 P1**。
- §7.5 标题改为「[已按主 Agent 裁决取实测 404]」，正文明确引用该 `[BASELINE_CHANGE]`，并写清"本轮 P2 只引用不复述、不改 P1"。

### ② ⚠️ 新发现并已报告：同一行的 **delete 格**也是 404（P1 写 200）

**发现经过**：核对 §7.5 时发现主 Agent 只改了 write 格，但**主 Agent 自己的实测表里 DELETE 也写着 404** ⇒ 逐项验证。写了三个独立探针（`final_probe.py` / `del_proof.py`），严格按 P1 表四 Given 构造（DB 核实：`entries.owner_id=1(bbb)` / `teams.owner_id=1(bbb)` / `team_members` 含 aaa）：

```
① aaa（非 owner 成员）DELETE d1  -> 404
   事后 bbb（owner）复读 d1      -> 200   ← entry 仍在 ⇒ 404 来自授权拒绝，非"删了但报错"
② bbb（owner）DELETE d2         -> 200   ← 对照：delete 功能正常
⇒ 非 owner 成员 delete = 404（P1 表四写 200）
```

**排除 allow_local 干扰**：`api/entries.py:478` 的 `allow_local = no_server_auth and current_user is None` —— 有效 JWT 是已认证用户（`current_user` 非 None）⇒ **不走旁路** ⇒ 该格是纯 L4 判定，不受 ※ 注覆盖。

**解释了 P1-review WARNING-新3 为何误判「数值不受影响」**：该 WARNING 已发现"探针用 `hdr_owner` 建 team entry ⇒ 实际 owner=A（A 兼 owner+member）"，但结论写"valid 200×4"。根因：`ensure()`/`mk()` 全用 `hdr_owner`（`probe-runtime-baseline.py:486-497`），`valid_jwt` 格永远是"owner 操作自己的 entry" ⇒ 必然 200。**我另跑了官方探针（`.agate-tmp/p2-arch-r2/baseline-rerun/out.json`）确认它仍给 write 200/delete 200，再按 Given 重构造才复现 404**——两条路径都留证。

**已请求主 Agent 复核（不阻塞定稿）**：无论 delete 格取 200 还是 404，**不影响 L4 write 档形态**。若最终改 404，L4 无需任何改动（delete 档本就不含 team 成员）；若保持 200，则 delete 档需加 team 成员谓词——但那样会与 write 档不一致（成员能删不能改），我已写明不建议。

### ③ §2 Q16 已补 L4 分档表（主 Agent 第 3 项要求）

新增「L4 的 action 分档表（定稿形态，P4 照此实现）」：
- **5×5 矩阵**（read/download/write/delete/share × `is_public`/owner/team 成员/admin 授权域/Grant 封闭键）
- **等价谓词形式**（read/download 档 5 项 ∨；write/delete/share 档仅 owner ∨ admin）
- **7 行实测依据表**（team read 200 / download 200 / write 404 / delete 404、非 owner 写公开 404、非 owner 读下载公开 200/200、owner 写删自己 200/200）
- **为什么必须分档**：`is_public`/team 成员表达**可见性**，write/delete/share 表达**处置权**；把可见性当处置权的充分条件等于"看得到就能改"——实测证明全仓不这么做，**team 只是同一原则的另一个实例，不是例外**。

### ④ §6 第 12b 条保留（主 Agent 特别提醒）

三条红灯保留在 §6：① 非 owner 写他人公开 → 拒 ② team 成员写/删 → 拒 ③ team 成员 read/download → 放行。并已把它写进 §2 Q16 的落点（"P3 红灯必须覆盖上表 7 行实测项"）。

### ⑤ 数字口径

B2 场景 **24**（A–G 七类），`24/24 符合`；判据性 **22**（24−S2−S14）；净新增覆盖 **20**（再扣 S17/S20）。主 Agent 已接受该口径。§6 第 11 条里残留的 "21/21" 已改为 "24/24"（全文 `21/21` 命中数 = 0）。

### 定稿门槛复验

| # | 项 | 结果 |
|---|---|---|
| 1 | check-frontmatter P2 | **exit 0** ✓ |
| 2 | B2 场景 | **24/24，P1 硬性 7/7，exit 0** ✓ |
| 3 | B1 矩阵 | **17/17，exit 0** ✓ |
| 4 | 自然收敛 | **0** ✓ |
| 5 | user_permission 定义 | **1 处** ✓ |
| 6 | 权衡/选择理由 | 6 处 ✓ |
| 7 | UI 三 checklist | 3 ✓ |
| 8 | Q1–Q16 | 16/16 ✓ |
| 9 | 假 review + check-gate | **exit 2**，RECONCILE **0 mismatches**，假 review 已删 ✓ |
| 10 | P1 完整性 | BDD 仍 **45**；P1 frontmatter **exit 0**；P1 由主 Agent 改（P2 未改） ✓ |

**最终指纹**：`P2-design.md` md5 **`f68a7b425019509fb8e8a82dbad60077`** / **1474 行** / **183119 B**。
**D1/D4/8.3 未推翻；BDD 未新增（仍 45）；`[PROD_NOT_TOUCHED]`。**

---

## r3 修复轮（第三轮，回应 P2-review-eng 的 X1–X4 + N5–N9）

`[PROD_NOT_TOUCHED]` 全部实测在 `/home/kity/oclab/peekview/.agate-tmp/p2-arch-r3/`
（`backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH`
+ `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0` + `PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0`）。
未触碰 `:8080` / `~/.peekview/` / pipx。

### 0. 本轮起点指纹

| 项 | 值 |
|---|---|
| 修订前 `P2-design.md` | md5 `f68a7b425019509fb8e8a82dbad60077` / 1474 行 / 183119 B |
| 评审基准 | `P2-review-eng.md` md5 `f68a7b42…`（同一指纹，无漂移） |

### 1. 本轮新增实测（4 个探针，先于改文档）

以下全部是**我自己跑的**，不引用复审者结论（复审者的实测另在 `P2-progress-eng-r2.md`）：

| # | 探针 | 结论（实测） |
|---|---|---|
| 1 | `.agate-tmp/p2-arch-r3/probe_cleanjar.py` | 48 格表四 + archived 五类主体 + 匿名端点 + create 容器 + expires_at + team admin 边界 + apikey 码 + share 档 + reads 端点 |
| 2 | `.agate-tmp/p2-arch-r3/probe_archived_precise.py` | archived 的**精确可见性谓词**：admin/entry owner/星标 各四类资源 |
| 3 | `.agate-tmp/p2-arch-r3/probe_team_owner.py` | **团队 owner（无 membership 行）也算 read/download 可见性**；team_owner ≠ team member |
| 4 | `.agate-tmp/p2-arch-r3/probe_star_delete.py` | star 档谓词 / delete 档 × archived / share 列表 / 匿名 401 口径 |

**关键新发现（复审者未覆盖，我自己实测）**：

1. **`team_owner` 是独立于 `team member` 的可见性谓词**。`can_read_entry` 形参里同时有 `is_team_member`
   与 `is_team_owner`（`entry_service.py:91`），`team_owner_exists` 出自 `team_membership.py:33`。
   实测：团队 owner **没有 `team_members` 行**（`probe_team_owner.py` 打印 `member_rows=[4]`，
   `team.owner_id=2`），但对 team entry 的 read/download/raw 均 **200**。
   ⇒ 设计的 L4 read/download 档若只写「team 成员」会**漏掉团队 owner**，与 archived 分档同一个陷阱。
2. **archived 的可见性谓词比复审者描述更精确**：实测 owner 对 **ownerless archived** 读 = **404**
   （不是 200），星标用户对 **ownerless 私有 archived** 读 = 200。⇒ archived 分支的正确形态是
   「先匿名守卫 → 再 (owner ∧ not ownerless) ∨ admin ∨ 活星标」，不是「owner ∨ admin ∨ 星标」。
3. **`POST /entries/{slug}/star` 的写入门槛 = read 可见性**（`entries.py:504` 直接调
   `service.get_entry`），所以 archived 的 read 分档会连带影响 star 路径。
4. **`expires_at` 过期在 read/download/raw 三条路径上全不生效**（owner 200 / 非 owner 404，
   仅由可见性决定）；`EntryStatus` 实测只有 ACTIVE/ARCHIVED/PUBLISHED，`active-expired` 行
   `status=EntryStatus.ACTIVE`。⇒ X2 的 `expired` 成员是无中生有，已删除。
5. **`GET/PATCH/POST members/DELETE members/DELETE team` 对 admin 全 404**（5 项），
   但 **`GET /entries/{slug}/reads` 对 admin 是 200**（`entries.py:392` 用 `is_admin` 旁路）。
   ⇒ 状态码映射表必须**按端点域**写，不能按"team 域 vs entry 域"两分。
6. **ApiKey：非 owner 403 / admin 200**（`apikey_service.py:143` 的 `if not is_admin and ...`）。
   ⇒ 复审者「ApiKey 对他人 key 返 403」成立，但设计不能把 admin 也写成 403。
7. **匿名 POST /entries = 201**（`auth.allow_anonymous_create` 默认 True）。
   ⇒ X4 的 `resource=None` 表单里，`create_entry` **不是"必然有主体"** 的路径。

### 2. X1–X4 逐条修法（改在哪个锚点、怎么验证）

| 阻塞 | 病灶 | 修法（落点） | 验证 |
|---|---|---|---|
| **X1** | `USER_ACTIONS` 漏 `download` / `ANONYMOUS_ACTIONS` 只有 `read` ⇒ download 全拒 | **根治而非补成员**：`USER_ACTIONS := set(action_to_scope) ∪ {account}`（派生式）；`ANONYMOUS_ACTIONS := set(anonymous_base) ⊕ anonymous_config_augment`。新增 `action_to_scope` 六行表（含 `download → read`，§2.16.8 有归属论证）与结构不变量 **I-A / I-B / I-C** | `verify_spec_derived.py` CHECK-3（不变量）+ CHECK-4（48 格差异 0）；改回 r2 原文则 CHECK-3 立刻红 |
| **X2** | `resource.status ∈ {archived, expired} ⇒ False` | ① 删除 `expired`（实测 `EntryStatus` 只有 active/archived/published）；② archived 改为 `status_tier.Entry`，与 `entry_service.py:419-431` **逐字一致**（admin 无条件 / owner / **活星标**，`is_public`、team 成员、team owner 都不授予）；③ 显式写 `expires_at_policy`（read 路径不生效、share 路径生效，各带实测） | `verify_archived_live.py`：**28/28 格**与文档一致；`pytest` 4 个相关文件 **60 passed**；CHECK-7 |
| **X3** | Team/ApiKey 未映射，admin 会凭空越权；状态码未定义 | `kind_tier` 覆盖 **5 类** `resource.kind`；**`Team` 与 `Container` 明确不含 `admin_domain`**（CHECK-8 机械断言）；新增 `deny_status`（Entry/Team/ReadStats **404**、ApiKey **403**、Container **422**），每项带代码锚点与既有测试名 | 实测基线入文档：admin 对他人 team 5 项全 404、admin 撤他人 key 200 / 非 admin 403、admin 往他人 team 建 entry 422 |
| **X4** | 无 `resource=None` 路径 | 补 `decide()` 第二形态 `resource is None ⇒ allow = Authority.ok ∧ CredentialLimit`，并**逐个列出**走该形态的 4 个端点（`GET /entries`、`GET /teams`、`GET /stars`、`DELETE /stars`）；**新建路径不走 None 而走 `Container`**（这样 I1/I2 在新建上仍有效） | `grep -c "resource is None"` = **11**（门槛 ≥1）；CHECK-6 断言"端点集 ≡ SPEC 声明" |

### 3. 本轮**额外发现并修掉**的两处（复审未点名，我自己实测出来的）

1. **`team_owner` 谓词缺失**（§2.16.4）：`can_read_entry` 形参里同时有 `is_team_member` 与 `is_team_owner`，
   团队 owner **没有 `team_members` 行**但对 team entry read/download/raw 均 200（实测 `member_rows=[4]`、`team.owner_id=2`）。
   若照 r2 的"team 成员"单项写，自建团队 owner 读自己团队 entry 会变 404 —— 与 X1 漏 `download` 同型（漏一个谓词维度）。
2. **`Container` 的匿名分支在模型里无来源**：匿名 `self_owned` 不成立，三个谓词全不成立 ⇒ 按模型应拒，
   但线上是 201。桥是 `entry_service.py:265-267` 的"匿名强制 `is_public=True`"。
   ⇒ 补 `public_container` 谓词。实测：匿名提交 `is_public=False` → **201 且实际 `is_public=True`/`owner_id=NULL`**；
   `allow_anonymous_create=False` → **401**。（同时确认 `Container` **不得**加 `admin_domain`，否则 admin 往他人 team 建 entry 会由 422 变 201。）

### 4. N5–N9 处置

| # | 处置 | 落点 |
|---|---|---|
| **N5** | **已修**：`action_to_scope` 六行表（`download → read` 有归属论证）；`USER_ACTIONS` 由它派生 | §2.16.8 / §2.16.2；CHECK-3 |
| **N5b** | **已修**：补 `share` 档实测——team 成员非 owner 对 team entry `POST /shares` = **404**（6 类 entry × 5 主体完整矩阵；admin 对 team entry 是 201 属现状旁路，见 R4） | §2.16.9(a) |
| **N6** | **已修**：删除自指断言 `grep -c "UserPermission(user, action)  ="`，改为 `grep -c "UserPermission(credential, action) ->"` = 1（实测 1，且是形式化块签名行、CHECK-1/2 会解析该块） | §6 第 11 条 |
| **N7** | **已修**：§7 头注的"待复核"改为"已裁决完毕"；§7.5 的 P1 引文更正为**两格都是 404**（逐字读 `P1:158` 确认 `BASELINE_CHANGE` ×2）；删除已失效的"若判定 delete 应保持 200"假设分支 | §7 头注 / §7.5 |
| **N8** | **已修**：§7.3 的 D4 行补「§7.4 的 3 个 admin 端点不计入 58、不被 scope 授予（C2）⇒ 不改变最小 Scope 结论」；I3 行补「`kind_tier.Team`/`Container` 无 `admin_domain`，由 CHECK-8 断言」 | §7.3 |
| **N9** | **已修**：`tests_filter` 引用文件存在性改为**脚本从 `dispatch_plan` 解析**：**21 个**不同文件 / **已存在 13 个**（原自报 18/9，漏算 b5 新增 4 个） | §8 |

### 5. 本轮核心机制：脚本 ≡ 文档（怎么做到、怎么防下次漂移）

**做法**：把形式化只写在**一处** —— §2.16.1 的 `<AUTHZ-SPEC>` YAML 块（`<!-- AUTHZ-SPEC-BEGIN/END -->` 包裹），
它是动作词表 / `action_to_scope` / 谓词定义 / 五类 `kind_tier` / `status_tier` / `deny_status` /
`resource_none` / `business_preconditions` / `expires_at_policy` / `endpoints` 的**唯一来源**。

验收脚本 `.agate-tmp/p2-arch-r3/verify_spec_derived.py` **不含任何字面副本**：
它 `yaml.safe_load` 该块拿常量；再从**文档正文的三张 markdown 档位表**解析（CHECK-2），
从 **`P1-requirements.md`** 解析表四 48 格期望（CHECK-4），两边对撞。

**为什么下次不会再漂移**（三条，逐条对应 r2 的失效模式）：

1. **两侧互为镜像检查**：改 SPEC 不改表 → CHECK-2 红；改表不改 SPEC → CHECK-2 红。r2 是"文档一套、脚本一套"，没有对撞面。
2. **常量改为派生而非手抄**：`USER_ACTIONS` 不再是字面集合，而是 `set(action_to_scope) ∪ {account}`；I-A 把这条派生关系变成断言。即使有人在别处再写一个字面集合，I-A 也会红。
3. **期望值来自上游基线而非设计自述**：CHECK-4 的 48 格期望从 `P1-requirements.md` 解析（P1 是权威基线）。设计若与基线漂移（r2 的 X1 正是这种形态），立刻红。

### 6. 门槛自检（8 项，全部实跑）

| # | 门槛 | 命令 | 结果 |
|---|---|---|---|
| 1 | frontmatter | `python3 ~/.agate/scripts/check-frontmatter.py P2-design.md` | **exit 0** ✓ |
| 2 | **表四 48 格全量** | `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_spec_derived.py` | **48 格逐格比对，差异 0 格**（CHECK-4b）；期望值从 `P1-requirements.md` **解析**，非硬编码 ✓ |
| 3 | **archived 五类主体** | `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_archived_live.py` | **28/28 格**（4 类 archived 资源 × 7 类主体）与文档一致，差异 0 格 ✓；既有回归 `pytest` 4 文件 **60 passed / 0 failed** |
| 4 | `grep -c "resource is None"` | `grep -c` | **11**（门槛 ≥1）✓ |
| 5 | L4 段内 `expired` 已清 | `§2.16.1–2.16.3` 段内 `expired` 计数 | **0**（`expired` 已改为 `expires_at_policy` 的时间比较 + 实测支撑，仅在 §2.16.7 的说明文字里出现）✓ |
| 6 | 副本 + 假 approved review → `check-gate.py P2` | `.agate-tmp/p2-arch-r3/gateprobe/` | **exit 2** ✓ |
| 7 | `make test-quick` | `make test-quick` | **exit 0**（1223 passed / 3 skipped，35.3s）—— 本轮**零代码改动**（`git diff --stat -- backend frontend-v3 packages scripts` 为空），跑它是为了确认基线未被扰动 ✓ |
| 8 | `check-gate.py P1` 仍 exit 2 | `check-gate.py P1 .` | **exit 2** ✓（P1 未被本轮改动：md5 仍 `b3b076ff32dfcf471c9e8a7db522cab6`，mtime 08:09 未变） |

### 7. 修订后指纹

| 项 | 修订前 | 修订后 |
|---|---|---|
| md5 | `f68a7b425019509fb8e8a82dbad60077` | **`50ca7c995d0d22fa0d04d2f20d2a8deb`** |
| 行数 / 字节 | 1474 / 183119 | **1946 / 215617** |
| BDD 数 | 45 | **45（未新增）** |
| `[SCOPE+]` | 4 条登记（§7.1 撤回 / §7.2 采纳 / §7.4 采纳 / §7.5 取 404） | **4 条不变**；本轮新增 **R11** 为风险登记（**不是** `[SCOPE+]`，不涉 P1 基线变更） |

### 8. 纪律自检

| 项 | 结果 |
|---|---|
| 不得推翻 10 条 | 全部保留：`decide()` 唯一出口 ✓ / admin 是 L3 因子（SPEC 块内 `is_admin` 计数 **0**，确认 L4 无形参）✓ / L4 按 action 分档 ✓ / Q14 裁决 ✓ / authlib 选型 ✓ / Q2 有状态无缓存 ✓ / D4 四类 scope ✓ / 候选 A/B/C 结论 ✓ / `[SCOPE+]` 四项状态 ✓ / D1/D4/8.3 未推翻 + 不新增 BDD + 不改 P1 ✓ |
| 不改 P1 | md5 `b3b076ff…` 未变；只引用不复述 ✓ |
| 不实现代码 | 零代码改动；验收脚本属 `minimal_validation`，全在 `.agate-tmp/p2-arch-r3/` ✓ |
| 环境隔离 | `[PROD_NOT_TOUCHED]`——全部实测用 `backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH` 指向 `.agate-tmp/p2-arch-r3/probe*/`，未触碰 `:8080` / `~/.peekview/` / pipx |

### 9. 临时产物清单（`.agate-tmp/p2-arch-r3/`，不入库）

| 文件 | 用途 |
|---|---|
| `verify_spec_derived.py` | **核心**：从文档派生常量 + 三张表 + P1 表四，9 项 CHECK |
| `verify_archived_live.py` | archived 28 格，期望从文档解析后实跑 HTTP 比对 |
| `probe_cleanjar.py` / `probe_archived_precise.py` / `probe_team_owner.py` / `probe_star_delete.py` / `probe_share_paths.py` / `probe_gaps.py` | 六组原始实测（干净 cookie jar；archived 精确谓词；team_owner；star/delete；share 全矩阵；缺口补齐） |
| `P2-design.before-r3.md` | 修订前副本（md5 `f68a7b42…`） |
| `gateprobe/` | 门槛 6 的假 approved review 副本 |

### 10. 最终门槛复核（修订后指纹 `24d62c969e23f9a713aacf75c6ad9b46` / 1947 行 / 215896 B）

| # | 门槛 | exit / 结果 |
|---|---|---|
| 1 | `check-frontmatter.py P2-design.md` | **0** |
| 2 | 表四 48 格全量（`verify_spec_derived.py`，10 项 CHECK） | **0**，`CHECK-4b 48 格逐格比对，差异 0 格` |
| 3 | archived 五类主体（`verify_archived_live.py`，28 格） | **0**，`28/28 格与文档一致，差异 0 格` |
| 4 | `grep -c "resource is None"` | **11**（≥1） |
| 5 | L4 段（§2.16.1–2.16.3）内 `expired` | **0** |
| 6 | 副本 + 假 approved review → `check-gate.py P2` | **2** |
| 7 | `make test-quick` | **0**（1223 passed / 3 skipped） |
| 8 | `check-gate.py P1` | **2** |

**最终指纹变更说明**：加 CHECK-9（`download` 与 `read` 的档位谓词集须完全相同 + P1 表四两列逐行同值）
后指纹由 `50ca7c99…` 变为 `24d62c96…`。CHECK-9 的作用是把 §2.16.8「download 归 read scope」这条
**归属论证**变成可判定断言——将来若真出现 read≠download 的格，该检查会红，逼我们重新裁决 scope 归属，
而不是让"多数格同值"这种经验判断悄悄失效。

`[PROD_NOT_TOUCHED]`

---

## [r4 定点修复] 2026-11-29 闭合 plan-eng-review r3（Z1–Z3 + N10 + N6b）

### 1. 源码与 OpenAPI 核实结论
- `create_app().openapi()` 实测共 **46 个 path / 58 条 HTTP 操作**（`TOTAL_OPS=58`）。
  - `<AUTHZ-SPEC>:723` 的 `/api/v1/files/{id}/content` 在全仓不存在；`api/files.py:186/227/305` 实际为 `/api/v1/entries/{slug}/files/{file_id}`、`/content`、`/render`。
  - 参数名对齐 OpenAPI 实测：`/api/v1/teams/{slug}/members/{user_id}`（原 `{uid}`）、`/api/v1/apikeys/{key_id}`（原 `{id}`）。
  - 其余 31 条非 `decide()` 操作实测分解：`account` **2**（`POST /auth/logout`、`GET /auth/me`）+ `forbidden_for_oauth` 非 decide **15**（加 `endpoints` 中的 `DELETE /apikeys/{key_id}` 共 **16** 既有）+ `public_or_redirect` **14**（`/`、`login`、`register`、`captcha/*`×3、`config/*`×3、`/health`、`/llms.txt`、`/metrics`、`/{path}`、`/{slug}/raw`）；加上 `endpoints` **27**（26 可授予 + 1 `DELETE /apikeys/{key_id}` `scope: forbidden`）= **58**。
- `tests/test_apikey.py:350-358` 实测：`allow_anonymous_create=False` 时匿名 `POST /api/v1/entries` 硬断言 **401**。
- `tests/test_team_validation.py:71-116` 实测：`TestBdd21`（未知/非成员 `team_id`）与 `TestBdd22`（匿名带 `team_id`）均硬断言 **422** `PARAMETER_VALIDATION_ERROR`。顺带发现并修补 `<AUTHZ-SPEC>:647` `public_container` 须加 `and container.team_id is None`，否则 `TestBdd22`（匿名+`team_id`）会误判允许。
- `api/apikeys.py:25/50/60/71`（4 处）与 `api/auth.py:208/234/258`（3 处）及 `auth.py:203-217`（`require_admin`）实测：仅靠 `require_auth`/`require_admin` 无法阻断 `OAUTH_ACCESS_TOKEN`；且因 §6 #3 要求 `auth.py` 不含 `oauth`/`grant`/`authorization_server`，`require_non_oauth_auth` 与 `ensure_first_party_credential` 落在 `security/credential_limit.py`，由 `auth.py::require_admin` 调用、由 `api/apikeys.py` 与 `api/auth.py` 敏感端点依赖。

### 2. Z1 / Z2 / Z3 / N10 / N6b 修复落点
- **Z1**：`<AUTHZ-SPEC>:738` 移除 `scope: delete`，改为 `scope: forbidden, tier: delete, resource: ApiKey`（路径 `/api/v1/apikeys/{key_id}`）；`forbidden` 不入 `scope_set` 与 `action_to_scope`（I-A/I-B/I-C 全保持）；`UserPermission` 允许已激活用户走 `forbidden`，`CredentialLimit` 对 `scope_action=="forbidden"` 阻断 `OAUTH_ACCESS_TOKEN`（返 403）而放行 `SESSION_JWT`/`MASTER_KEY`/存量 `API_KEY(scopes=NULL)`；16+3「不可授予·禁止」统一由 `require_non_oauth_auth` + `require_admin`（调 `ensure_first_party_credential`）阻断；`dispatch_plan` 中 `b6` 增 `api/apikeys.py`（3 文件）、`b10` 增 `api/auth.py`（2 文件）；§6 增第 20 条全集 403 红灯。
- **Z2**：统一 §1.1 M2 / §2.16.5 / §2.16.6 为 `decide() -> Decision(allow, failed_layer, reason)`；`<AUTHZ-SPEC>` 新增 `layer_status`（`L3→401`、`L2→403`、`L4→deny_status[resource.kind]`），保住 `test_apikey.py:356`（401）、BDD-23（403）与 `test_team_validation.py:71-116`（422）；修正 `public_container` 增 `container.team_id is None`；§6 第 20 条补三层区分红灯。
- **Z3**：删除 `<AUTHZ-SPEC>` 虚构路径 `/api/v1/files/{id}/content`，替换为 `api/files.py` 真实 3 路由（`/api/v1/entries/{slug}/files/{file_id}`、`/content`、`/render`）；对齐 `{user_id}` / `{key_id}` 参数名；`<AUTHZ-SPEC>` 补全 `non_decide_endpoints`（`account` 2 + `forbidden_for_oauth` 15 + `public_or_redirect` 14）与 `oauth_added_forbidden_for_oauth` 3，58 条总账 100% 闭环；同步更新 Q13 表格与 §6 #17/#19、§7.3 OpenAPI 操作数口径。
- **N10**：`<AUTHZ-SPEC>` 的 `predicate_defs.team_member` 改为 `resource.key if resource.kind == 'Team' else resource.team_id`，同步澄清 §2.16.5 `Team` 表行（`Team` 无 `team_id` 列，不触发 `admin_domain`，成员读取 `resource.key` 即 `team.id` 返回 200）；§6 第 20 条补成员读 200 红灯。
- **N6b**：§6 #11 改为 `grep -c "^UserPermission(credential, scope_action) ->" P2-design.md` == `1`（实测命中唯一签名行 `:756`）。

### 3. r4 验证与指纹
- **`## UI 设计` 零变动**：与 r3（`24d62c96…`）字节比对 `UI_IDENTICAL=True`（26812 B == 26812 B）。
- **`verify_spec_derived.py`（含新增 CHECK-10）**：**11/11 checks PASS**（`openapi=58 ops, SPEC=27+2+15+14=58, 0 hallucinated, 0 missing, Z1 scope:forbidden ok`；48 格差异 0 格）。
- **N6b `grep -c "^UserPermission(credential, scope_action) ->" P2-design.md`**：**1**。
- **`check-frontmatter.py P2-design.md`**：exit **0**。
- **副本假 approved review `check-gate.py P2`**（`.agate-tmp/p2-arch-r4/gateprobe/`）：exit **2**。
- **`check-gate.py P1`**：exit **2**。
- **r4 新指纹**：md5 `497a13372e84bff08ee04624f02e434b` / **2023 行 / 225872 B**。
- `[PROD_NOT_TOUCHED]`

---

## [r5 定点修复 Z4] 2026-11-29 闭合 `self_owned` 与 `Container` 未知 `team_id` 边界

1. **`P2-design.md:648`（`<AUTHZ-SPEC>.predicate_defs.self_owned`）**：补全 `and resource.team_id is None`，确保 `team_id != None` 时 `self_owned` 必为 `False`，阻止非成员或非成员 admin 向他人 team 注入 entry。
2. **`P2-design.md:1001-1006`（`§2.16.6`）与 `§6 #20`**：明确请求携带非空 `team_id` slug 但库中查无此团队（如 `test_team_validation.py:76` `"no-such-team"`）时，绝不折叠为 `team_id=None`，须直接按 L4/Container `ParameterValidationError` 返 **422**（或传非 `None` 未解析哨兵令四谓词全 `False` → 422）；并在 `§6 #20` 补全 `Container` 四分支红灯断言。
3. **`verify_spec_derived.py` 新增 `CHECK-11`（+ `§2.16.10` / `§6 #19` 同步）**：校验 `self_owned` / `public_container` 均含 `team_id is None`，并直接对 `Container` 四分支（非成员普通/admin 传他人 `team_id` → 422、未知 `team_id` 哨兵 → 422、个人 `team_id=None` → 201、匿名+`team_id` → 422、成员正例 → 201）求值全部通过，跑出 **12/12 checks PASS**（exit 0）。
4. **自检与指纹**：
   - `P2-design.md` 新指纹：md5 `0fbef1cbf7918508518cc4d1fcbfdd84` / **2026 行 / 227160 B**。
   - `## UI 设计` 节 md5 仍为 `d9f278564ae9ec9609fd60c48e3b9a8f`（26812 B，零变动）。
   - `check-frontmatter.py P2-design.md` exit **0**；假 review 副本 `check-gate.py P2` exit **2**。
   - `[PROD_NOT_TOUCHED]`
