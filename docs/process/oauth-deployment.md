# OAuth 部署与运维指南（TPV0107）

> 适用版本：Peekview ≥ 0.28.0（本文件随 TPV0107「统一访问认证与 MCP 授权体系建设」引入）。
> 目标：让自部署实例能在**不依赖任何中心服务**的前提下，按需启用 OAuth，并知道如何迁移、升级、回滚与排障。

---

## 1. 配置

OAuth 由实例级配置控制，**默认关闭**。关闭时 Peekview 的全部既有功能（用户名密码登录、`pv_` API Key、分享链接、MCP `pv_` 模式）行为不变，且不暴露任何 OAuth 路由或数据表。

### 1.1 环境变量

所有配置走 `PEEKVIEW_OAUTH__*` 前缀（`__` 表示嵌套）。

| 变量 | 默认值 | 说明 |
|---|---|---|
| `PEEKVIEW_OAUTH__ENABLED` | `false` | 总开关。关闭时 OAuth 路由不注册、AS 表不建、无 `.well-known` 元数据 |
| `PEEKVIEW_OAUTH__ISSUER_URL` | 空 | AS 的 `issuer` 标识。留空则由 `server.base_url` 推导；**反向代理后必须显式设置**为对外可达的 URL |
| `PEEKVIEW_OAUTH__CLIENT_REGISTRATION` | `disabled` | `disabled`（仅管理员手工注册 Client）/ `dynamic`（放宽注册策略面，为将来 DCR 预留）。**本版本未实现 RFC 7591 动态注册**，因此 AS 元数据在任何取值下都**不公布** `registration_endpoint`；注册客户端始终走 `POST /api/v1/admin/oauth/clients` |
| `PEEKVIEW_OAUTH__ALLOWED_SCOPES` | `["read", "write"]` | 允许 Client 申请的 scope 子集，必须是 `{read, write, share, delete}` 的子集 |
| `PEEKVIEW_OAUTH__ACCESS_TOKEN_TTL_SECONDS` | `3600` | 访问令牌有效期 |
| `PEEKVIEW_OAUTH__REFRESH_TOKEN_TTL_SECONDS` | `2592000` | 刷新令牌有效期（30 天） |
| `PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS` | `false` | 是否允许注册无 `client_secret` 的公共客户端（PKCE）。**MCP 走 PKCE，故需 `true`** |

### 1.2 关键约束（必须成对理解）

- **`allow_public_clients=false` 会拒绝公共客户端注册**。若你要接 MCP Client（PKCE 流程），必须设 `PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS=true`，否则注册请求返回 4xx。
- **`issuer_url` 与反向代理**：`issuer` 必须与令牌里的 `iss` claim、以及 `.well-known` 里公布的 `issuer` **完全一致**。反代改了 scheme/host 却不设 `issuer_url`，会导致令牌校验按 `iss` 全数拒绝。
- **`allowed_scopes` 是上限而非授予**：Client 申请超过该集合的 scope 会被拒；实际授予还要经过用户在授权确认页勾选的范围。
- **🔴 必须配置 `PEEKVIEW_SERVER__BASE_URL` 或 `PEEKVIEW_OAUTH__ISSUER_URL`，否则授权确认一律被拒**。
  授权确认的「同源」校验**只信任部署侧配置**，绝不使用请求自身的 `Host` 头（否则任何能改写 `Host` 的中间层或非浏览器客户端都能自证同源）。两者都为空时，`POST /api/v1/oauth/authorize/consent` 返回 **403 `CSRF_ORIGIN_UNCONFIGURED`**，即"OAuth 开启了但确认页点了没反应"。
  - 反向代理/隧道部署：设 `PEEKVIEW_OAUTH__ISSUER_URL` 为对外访问地址。
  - 单机/回环部署：设 `PEEKVIEW_SERVER__BASE_URL=http://127.0.0.1:<port>`（`make debug-start` 已自动注入）。
  - **注意**：`server.cors_origins` **不是**同源基准，把它填进来并不能替代本项。
- **AS 签名密钥**：`PEEKVIEW_OAUTH__SIGNING_SECRET` 默认留空，此时**回落使用会话 JWT 的密钥**（`~/.peekview/.secret_key`）。这不会让伪造令牌生效（`at_` 还需通过签名之外的库状态四层校验与 scope 三层交集），但意味着一次密钥文件泄露会同时影响会话与 OAuth 两面。要隔离风险，请显式设置该变量（建议 32 字节以上随机值）。

---

## 2. 迁移

### 2.1 表结构

启用后新增四张表（**全部 `user_id` 为普通整数列，不设数据库外键**，以便未来拆库）：

| 表 | 用途 |
|---|---|
| `oauth_clients` | 注册的客户端（`client_id` / 名称 / 重定向 URI 白名单 / 授权类型 / 认证方式） |
| `oauth_grants` | 用户对某客户端的授权（含 `scopes`、有效期、撤销时间） |
| `oauth_tokens` | 有状态令牌（仅存 `sha256` 摘要，不存明文） |
| `oauth_consent_pending` | 授权确认流程的待决状态（含 `csrf_token_hash`、`code_challenge`） |

另有 `api_keys` 表**新增可空列 `scopes`**：`NULL` 表示该 Key 保持全权（与升级前行为一致），非空表示限权。

### 2.2 迁移行为

- 迁移是**幂等**的：重复启动不会重复建表或重复加列。
- **关闭 OAuth 时不会建这四张表**。若你曾启用后又关闭，表与数据会保留，不会被自动删除。
- 升级既有实例**无需手动迁移命令**，首次以 `enabled=true` 启动时自动完成。

### 2.3 升级前检查

1. 确认 `VERSIONS.json` 中的 `peekview` 版本 ≥ 0.28.0。
2. 备份数据库（至少 `peekview.db` 与 `data/` 目录）。
3. 在**隔离实例**（不同 `DATA_DIR` / `DB_PATH` / 端口）先验证 OAuth 开启后的行为，再动生产。

---

## 3. 升级（启用 OAuth 的标准步骤）

```bash
# 1) 升级程序
pipx upgrade peekview

# 2) 配置 OAuth（示例：启用 + 允许公共客户端 + 显式 issuer）
export PEEKVIEW_OAUTH__ENABLED=true
export PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS=true
# 与 MCP PRM 的 scopes_supported 对齐（若后端仅开放 read/write，请同步设 MCP_OAUTH_SCOPES=read,write）
export PEEKVIEW_OAUTH__ALLOWED_SCOPES='["read","write","delete"]'
export PEEKVIEW_OAUTH__ISSUER_URL=https://your.host.example

# 3) 重启
sudo systemctl restart peekview
```

### 3.1 验证启用结果

```bash
# AS 元数据（应 200 application/json，且不含 registration_endpoint）
curl -s -H 'Accept: application/json' https://your.host.example/.well-known/oauth-authorization-server

# 受保护资源元数据（RFC 9728）
curl -s -H 'Accept: application/json' https://your.host.example/.well-known/oauth-protected-resource

# 关闭状态下这两条应返回 404（而不是被 SPA 吞成 200 HTML）
```

> **注意**：若实例配置了全局 master key（`PEEKVIEW_SERVER__API_KEY`），`.well-known/*` 与 `/oauth/*` 在中间件层已放行，不需要额外白名单。

### 3.2 注册第一个 Client（并在 seed 环境产生授权记录）

BDD-44 要求「按文档执行 seed 后，用户的『已授权应用』页面有内容」。达成路径如下（debug/seed 环境）：

```bash
# 1) 灌入 seed 数据（会以 alice 身份幂等注册公共客户端 client_id=mcp）
make debug-seed

# 2) 确认客户端已存在（alice 是首个用户，自动为 admin）
curl -s -H "Authorization: Bearer $ALICE_JWT" \
  http://127.0.0.1:8888/api/v1/admin/oauth/clients

# 3) 在浏览器完成一次授权（产生 1 条 oauth_grants 记录）
#    http://127.0.0.1:8888/oauth/authorize?client_id=mcp&redirect_uri=...&response_type=code&scope=read%20write&state=seed&code_challenge=...&code_challenge_method=S256

# 4) 打开 http://127.0.0.1:8888/settings?tab=authorized-apps —— 页面应列出该授权
```

**为什么必须先有 Client**：`client_registration` 默认为 `disabled`（无 DCR），因此不存在"客户端自助注册"的路径；没有 Client 就没有授权入口，页面必然是空态。生产环境同理——由管理员用 `POST /api/v1/admin/oauth/clients` 注册（见 §4.1）。

---

## 4. 运维

### 4.0 MCP Server 侧的 OAuth 配置（`MCP_OAUTH_*`）

MCP Server 是**独立的 Node 进程**，它不读取 `PEEKVIEW_OAUTH__*`，而用自己的一组环境变量（也支持写入 MCP 配置文件，环境变量优先）：

| 变量 | 说明 |
|---|---|
| `MCP_OAUTH_ENABLED` | MCP 侧是否启用 OAuth 模式。**默认 `false`**，此时只接受 `pv_` API Key（与升级前行为一致） |
| `MCP_OAUTH_CLIENT_ID` | MCP 在 Peekview 注册的 `client_id`（如 §3.2 的 `mcp`） |
| `MCP_OAUTH_CLIENT_SECRET` | 机密客户端的 secret；公共客户端（PKCE）留空 |
| `MCP_OAUTH_REFRESH_TOKEN` | **该 MCP 实例专属的下游凭证**，用于换取访问令牌 |
| `MCP_OAUTH_ISSUER_URL` | Peekview AS 的 issuer，须与 `PEEKVIEW_OAUTH__ISSUER_URL` 一致 |
| `PEEKVIEW_API_KEY` | **OAuth 模式下必填**。一个 `pv_` API Key，作为 MCP 调用「令牌自省」端点时的**调用方凭证**。自省端点是第一方专用（OAuth token 作调用方会被 403），所以缺它时 MCP 无法校验任何客户端 token。注意：**进程仍会正常启动**（无启动期校验），但**首个 `/mcp` 请求会返回 500**，错误文案含 `MCP OAuth misconfigured` —— 请据此排查，不要误判为后端宕机（503）|

**四个必须知道的行为**（否则会踩坑）：

0. **必须提供 `PEEKVIEW_API_KEY`（`pv_` key）**。MCP 校验客户端 token 的方式是调用后端的
   `POST /api/v1/auth/oauth/introspect`：**它自己是调用方（用 `pv_` key），待校验的 token 放在请求体里**。
   这样既不违反 MCP「不得透传客户端 token」的硬要求，又能拿到后端的权威校验结果。
   自省端点是第一方专用，**OAuth token 不能当调用方**，所以只配 `MCP_OAUTH_*` 而不配 `PEEKVIEW_API_KEY` 会在首个请求时抛错。
   **⚠️ 该 key 必须具备全部四个粗粒度 scope（`read`/`write`/`share`/`delete`，即"不限权的全权 key"）。**
   等价地：**创建时不传 `scopes` 的 legacy key（存为 `NULL`）也视为全权，同样可用**。
   自省端点属于第一方专用端点，权限模型要求 `API_KEY` 的 scope 集合**等于**全量集合才放行；
   实测 `["read"]`、`read+write`、`read+write+share`、`read+write+delete` **一律 403**，只有全量 scope 才 200。
   配成限权 key 的后果是**所有客户端 token 静默 401**（OAuth 路径整体不可用），请勿按"最小权限"直觉收敛这把 key。

1. **一个 MCP 实例只服务一个用户**。MCP 用 `MCP_OAUTH_REFRESH_TOKEN` 的**属主身份**出站；入站 `at_` token 必须先被后端严格校验（签名/`exp`/`aud`/`iss`/库状态），且**校验得到的用户必须与换取结果一致**，否则 `401`。这是"禁止静默冒充任意调用者"的代价（P4 评审 BLOCKER-1）。
   → **多用户场景应为每个用户/每个实例配置独立的 `MCP_OAUTH_REFRESH_TOKEN`**。
2. **换取一次、缓存复用**。MCP 不再对每个 `/mcp` 请求换取下游凭证（那会因 refresh 轮换而互相吊销）；换取结果落盘（`0600`）以便进程重启后复用，避免重放旧 refresh 触发整链吊销（BLOCKER-2）。
   → 蓝绿部署若共享同一 refresh token，仍无法完全串行，缓解为"落盘重读 + 重试一次"；**建议每实例独立 client 凭证**。
3. **`MCP_OAUTH_ENABLED=false` 时**，MCP 只认 `pv_`，不暴露 PRM 元数据，行为与升级前完全一致。

### 4.1 客户端管理（管理员）

三个端点，全部要求管理员身份：

| 方法 | 路径 | 行为 |
|---|---|---|
| `POST` | `/api/v1/admin/oauth/clients` | 创建（首次 `201`）或幂等更新（再次 `200`）。公共客户端（`token_endpoint_auth_method=none`）需 `allow_public_clients=true` |
| `GET` | `/api/v1/admin/oauth/clients` | 列出全部客户端 |
| `DELETE` | `/api/v1/admin/oauth/clients/{client_id}` | 删除/禁用客户端，**并立即吊销其下全部 Grant 与 Token** |

⚠️ **OAuth 访问令牌不能调用这三个端点**（即使该令牌属于管理员）。这类"第一方专用"端点在 L2 层对 `OAUTH_ACCESS_TOKEN` 一律返回 `403`——这正是防止第三方应用借 scope 提权的边界。

### 4.2 用户自助撤销

用户可在「设置 → 已授权应用」查看并撤销自己的授权（`GET/DELETE /api/v1/auth/oauth/grants`）。撤销后该 Grant 下的所有访问令牌与刷新令牌**立即失效**（有状态校验，非"仅改标记"）。

### 4.3 撤销语义速查

| 撤销对象 | 生效方式 | 立即性 |
|---|---|---|
| 用户禁用 | 令牌校验时查 `User.is_active` | 立即 |
| API Key 删除 | 查 `api_keys` 行 | 立即 |
| OAuth Grant 撤销 | 查 `oauth_grants.revoked_at` | 立即 |
| OAuth Client 删除/禁用 | 查 `oauth_clients` | 立即 |
| 分享链接撤销 | 查 `entry_shares.revoked_at` | 立即 |

四类撤销的实测延迟可用 `scripts/measure-revocation-latency.py` 复测（输出方法/实测值/环境三字段）。

---

## 5. 回滚

OAuth 关闭是**配置级回滚**，不涉及数据删除：

```bash
export PEEKVIEW_OAUTH__ENABLED=false
sudo systemctl restart peekview
```

关闭后：

- 既有登录、`pv_` API Key、分享、MCP `pv_` 模式**全部照常工作**；
- OAuth 路由不再注册，`.well-known` 元数据消失；
- 四张 AS 表**保留在库中**（不删除，便于再次开启）；已签发的 `at_` 令牌不再被接受。

若需**彻底移除** OAuth 数据，请先确认无外部集成依赖，再手工删除四表（`oauth_clients` / `oauth_grants` / `oauth_tokens` / `oauth_consent_pending`）——这是破坏性操作，协议流程不代劳。

### 5.1 回滚到旧版本程序

由于新版本只**新增**表与可空列、不修改既有列，回滚到旧版本后旧程序可正常读写既有表。新增的四张表对旧版本不可见，不影响其运行。

---

## 6. 排障

| 现象 | 可能原因 | 处理 |
|---|---|---|
| `.well-known/*` 返回 `404` 且 body 含 "Entry not found" | OAuth 未启用，请求落进 SPA catch-all 的 slug 解析 | 确认 `PEEKVIEW_OAUTH__ENABLED=true` 并重启 |
| `.well-known/*` 返回 `200 text/html` | 同上（浏览器默认 `Accept` 会走到 HTML 分支） | 用 `Accept: application/json` 复验；启用 OAuth 后此现象消失 |
| 注册公共客户端返回 `400/403/422` | `allow_public_clients=false` | 设为 `true` |
| 令牌全部校验失败、日志提示 `aud`/`iss` 不匹配 | `issuer_url` 与实际访问地址不一致（反向代理常见） | 显式设置 `PEEKVIEW_OAUTH__ISSUER_URL` |
| OAuth 令牌调用管理端点返 `403` | **预期行为**（第一方专用端点拒绝第三方令牌） | 用会话凭据或 `pv_` Key |
| 授权确认页提示 CSRF 校验失败 | 缺少 `X-CSRF-Token`、`Origin` 跨站、或确认页停留过久致 `pending` 过期 | 重新发起授权流程 |
| 授权确认页点了没反应，返回 `403 CSRF_ORIGIN_UNCONFIGURED` | 未配置 `server.base_url` / `oauth.issuer_url`（同源基准只信部署配置） | 见 §1.2 最后两条，配置其一并重启 |
| `/settings?tab=authorized-apps` 一直空态 | 该用户从未完成授权（无 Grant 记录） | 按 §3.2 完成一次授权；生产环境先确认管理员已注册 Client |

---

## 7. 安全注意事项

- **令牌不落明文**：`oauth_tokens` 只存 `sha256` 摘要。
- **Scope 不能提权（I1）**：实际权限 = 用户自身权限 ∩ 凭证/Grant 范围 ∩ 资源规则，三者**同时**满足才放行。
- **缺省拒绝（I2）**：OAuth 访问令牌若 scope 缺失或为空，一律拒绝——**不存在"无 scope = 无限 scope"**。
- **资源规则不可被 scope 短路（I3）**：即使持有 `read` scope 且是管理员，仍须通过资源自身的可见性规则（如 team 成员约束）。
- **MCP 不透传客户端令牌**：MCP Server 不会把收到的令牌原样转发给 Peekview API，而是换取下游凭证，避免 passthrough 反模式。
- **`pv_` API Key 仍是全权凭证**：管理员用自己创建的 `pv_` Key 可调用管理端点。这是既有语义，本次未改变（D4 明确"本次不强制引入 API Key Scope"）；如需限权，可为 Key 设置 `scopes`。

---

## 8. 接入 ChatGPT 与 Gemini 远程 MCP 指南

从本版本起，PeekView 后端与 `@peekview/mcp-server` 完整支持 **OpenAI ChatGPT（Plugins / Custom MCP）** 与 **Google Gemini（Connected Apps / Custom MCP）** 的远程多用户 OAuth 2.1 接入。

### 8.1 PeekView 后端推荐环境变量

```bash
export PEEKVIEW_OAUTH__ENABLED=true
export PEEKVIEW_OAUTH__ISSUER_URL=https://peek.example.com
export PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS=true
# Gemini 自动发现必需（RFC 7591 DCR），ChatGPT 同样支持
export PEEKVIEW_OAUTH__CLIENT_REGISTRATION=dynamic
# ChatGPT 首选客户端识别方式（CIMD），可选配 PEEKVIEW_OAUTH__CIMD_ALLOWED_HOSTS='["chatgpt.com"]'
export PEEKVIEW_OAUTH__CIMD_ENABLED=true
# 如需适配 Gemini Persistent Linking（刷新时返回同一 refresh_token 并延长有效期），设为 persistent；默认 rotate
export PEEKVIEW_OAUTH__REFRESH_TOKEN_ROTATION=persistent
```

### 8.2 MCP Server 远程多用户模式环境变量

```bash
export MCP_MODE=remote
export MCP_OAUTH_ENABLED=true
# MCP Server 对外访问基址（用于 PRM resource、WWW-Authenticate 与 RFC 8707 expected_audience）
export MCP_PUBLIC_URL=https://mcp.example.com
export MCP_OAUTH_ISSUER_URL=https://peek.example.com
export PEEKVIEW_URL=http://127.0.0.1:8080
# PeekView Web 对外访问基址（用于生成的条目分享链接，必填）
export PEEKVIEW_PUBLIC_URL=https://peek.example.com
# 第一方调用方凭证（全权 pv_ key，用于调 /api/v1/auth/oauth/exchange 换取每用户下游令牌）
export PEEKVIEW_API_KEY=pv_your_full_privilege_key
# 精确 Origin 白名单（用于浏览器/平台跨域与 DNS rebinding 防护）
export MCP_CORS_ORIGINS=https://chatgpt.com,https://gemini.google.com
# 注意：多用户远程模式无需设置 MCP_OAUTH_REFRESH_TOKEN
```

### 8.3 协议能力核对清单

- **发现端点**：
  - AS：`/.well-known/oauth-authorization-server` 与 `/.well-known/openid-configuration`（公布 `authorization_response_iss_parameter_supported: true`、按配置公布 `registration_endpoint` 与 `client_id_metadata_document_supported: true`）
  - MCP PRM：`/.well-known/oauth-protected-resource` 与 `/.well-known/oauth-protected-resource/mcp`（RFC 9728 路径插入）
- **授权与令牌**：
  - 强制 PKCE S256、RFC 9207 授权回调附带精确 `iss`、RFC 8707 `resource` 绑定至访问令牌 `aud`、兼容 `offline_access` 协议 scope
  - 多用户入站令牌通过第一方受保护端点 `POST /api/v1/auth/oauth/exchange` 换取同用户、同 scope 子集的短生命周期 `aud=peekview-api` 下游令牌（无 passthrough）
- **ChatGPT 工具与多账号识别**：
  - `tools/list` 为全部工具声明 `annotations` 与 `_meta.securitySchemes`
  - 提供只读 `get_profile` 工具（`_meta["openai/profile"]: true`，返回稳定不可变 `id: "pv_user_<id>"`）
