# GOAL: PeekView MCP OAuth 2.1 适配 Gemini 与 ChatGPT 远程接入

## 1. 北极星目标

在 `TPV0107` 已落地的四层授权体系（L1 认证 / L2 凭证与 Grant 限制 / L3 用户权限 / L4 资源决策）基础上，补齐 **Google Gemini（Connected Apps / Custom MCP）** 与 **OpenAI ChatGPT（Plugins / Custom MCP）** 所需的完整 OAuth 2.1 协议与多用户 MCP 适配能力，使远程部署的 `peekview-mcp` 能够直接作为 OAuth 2.1 受保护 MCP 服务器接入 Gemini 与 ChatGPT，同时 100% 保持现有 `pv_` API Key、本地单用户模式、以及全部既有 TPV0107 BDD 测试向后兼容。

## 2. 现状盘点与核心差距（基于 `main@8b6e5390` 实测代码核对）

| 编号 | 差距项 | 影响平台 | 目标状态与已核实设计约束 |
|------|--------|----------|--------------------------|
| G1 | 缺少 RFC 9207 `iss` 授权回调参数与声明 | ChatGPT | ✅ 已完成（T001/T002）：AS 元数据声明 `true`，`approve`/`deny` 回调均附带精确匹配 `issuer` 的 `iss` |
| G2 | 缺少 `/.well-known/openid-configuration` 发现别名 | Gemini / ChatGPT | ✅ 已完成（T001）：挂载于 SPA catch-all 之前，任意 `Accept` 返回 `200 application/json` |
| G3 | 缺少 RFC 7591 动态客户端注册（DCR） | Gemini（必需）/ ChatGPT | `client_registration="dynamic"` 时开放 `POST /oauth/register` 并在 AS 元数据公布 `registration_endpoint`；默认 `disabled` 不公布 |
| G4 | 缺少 CIMD（Client ID Metadata Documents） | ChatGPT（首选） | 支持 HTTPS URL 作为 `client_id`（SSRF 防护 + 校验），**校验通过后同步 upsert 到 `oauth_clients` 表**以兼容 `resolve_access_token` 的 DB 状态校验与管理员吊销 |
| G5 | 缺少 RFC 8707 `resource` 透传与 `aud` 绑定 | ChatGPT / MCP 2025-11-25+ | `OAuthConsentPending` 幂等迁移新增 `resource` 列；授权→换令牌将 `resource` 绑定至访问令牌 `aud`；前端 `OAuthConsentView` 透传 `resource`；未传 `resource` 时回退默认 `peekview-api` 兼容旧测试 |
| G6 | Refresh Token 仅支持强制轮换，冲突 Gemini Persistent Linking | Gemini | 支持配置项 `refresh_token_rotation: "rotate" | "persistent"`（默认 `rotate` 兼容全部既有测试）；`persistent` 模式下延长原 RT 有效期并返回同一 RT |
| G7 | MCP Server OAuth 仅支持单用户预置 RT，且 `introspect` 硬编码 `aud=peekview-api` | Gemini / ChatGPT 多用户 | `introspect` 支持可选 `expected_audience`；新增第一方受保护令牌交换端点，用 `expected_audience=<mcp_resource>` 验签入站令牌后签发同用户、同 scope 子集的短生命周期 `aud=peekview-api` 下游令牌；MCP 按 `(user_id, scope)` 短期缓存，严禁 passthrough |
| G8 | MCP PRM 路径插入、`isValidOrigin` 公网拦截、工具元数据与 `get_profile` 缺失 | ChatGPT / Gemini / MCP 规范 | 挂载 `/.well-known/oauth-protected-resource/mcp`；修复 `isValidOrigin` 的 `startsWith` 前缀风险并支持显式远端 Origin 列表；工具声明 `annotations` & `_meta.securitySchemes`；提供只读 `get_profile` 工具（`_meta["openai/profile"]: true`） |

## 3. 明确范围契约与非目标（防止范围蔓延）

- **Scope 契约**：AS 元数据 `scopes_supported` 仅公布配置的业务 scope（如 `read`, `write`, `delete`, `share`）及可选协议 scope `offline_access`（若客户端请求 `offline_access`，视为允许下发 Refresh Token 而不触发 `scope_forbidden`，且不参与业务 L2 权限交集）；**本阶段不公布 `openid`/`email`/`profile`**（避免客户端误请求未实现的 OIDC UserInfo/ID Token）。
- **明确非目标（本阶段不做）**：
  - 完整 OIDC Provider（`id_token` 签发、`/userinfo`、ChatGPT Enterprise 域校验）。
  - `private_key_jwt` 客户端断言认证（ChatGPT CIMD 支持 `none` + PKCE S256 公共客户端，本阶段覆盖 `none` / `client_secret_basic` / `client_secret_post`）。
  - 传输层 mTLS（属于反向代理/网关层配置，写入部署文档即可）。
  - `VERSIONS.json` 版本号 bump 与发版（待合入 `main` 后另行发布）。

## 4. 最终验收标准（DoD）

1. **协议发现**：PeekView AS 与 MCP Server 均满足 RFC 8414 / RFC 9728（含 `/mcp` 路径插入） / RFC 9207；任意 `Accept` 头均返回 `200 application/json`。
2. **客户端注册**：同时支持管理员预注册、RFC 7591 DCR（`dynamic` 模式）、以及 HTTPS CIMD（ChatGPT）。
3. **授权与令牌**：PKCE S256 强制；RFC 8707 `resource` → `aud` 校验生效（`aud=<mcp_resource>` 令牌无法直接调用 PeekView 业务 API，仅能通过 MCP 交换为 `aud=peekview-api` 下游令牌）；支持 `rotate` 与 Gemini `persistent` 两种 Refresh 策略；`revoke` 立即生效。
4. **多用户远程 MCP**：两个不同用户（如 Alice、Bob）分别通过 OAuth 获取各自 `at_` 令牌后，均可同时调用同一远程 `peekview-mcp` 实例，严格隔离各自数据权限且不向后端透传原始客户端令牌。
5. **全量绿灯**：
   - 后端：`env -u PYTHONPATH backend/.venv/bin/ruff check backend/peekview/ backend/tests/` 退出码 0
   - 后端：`cd backend && env -u PYTHONPATH .venv/bin/pytest tests/ -q` 全量通过
   - 前端：`cd frontend-v3 && npx vue-tsc --noEmit && npm run build` 退出码 0
   - MCP：`cd packages/mcp-server && npm run build && npm test` 全量通过
   - 文档：`docs/process/oauth-deployment.md` 与 `CHANGELOG.md`（`[Unreleased]`）同步更新。

## 5. 技术栈与核心命令

- **Backend**：Python 3.11 + FastAPI + SQLModel + SQLite（WAL+FTS5）+ Authlib + python-jose
  - 环境初始化（必须隔离 `PYTHONPATH`）：`cd backend && env -u PYTHONPATH python3 -m venv .venv && env -u PYTHONPATH .venv/bin/pip install -e ".[test]" ruff`
  - Lint：`env -u PYTHONPATH backend/.venv/bin/ruff check backend/peekview/ backend/tests/`
  - Test：`cd backend && env -u PYTHONPATH .venv/bin/pytest tests/test_oauth_mcp_compat.py tests/test_tpv0107_*.py -q`
- **Frontend**：Vue 3 + TypeScript + Vite
  - Typecheck & Build：`cd frontend-v3 && npx vue-tsc --noEmit && npm run build`
- **MCP Server**：Node.js ≥18 + TypeScript + Express + `@modelcontextprotocol/sdk` + Vitest
  - Build & Test：`cd packages/mcp-server && npm run build && npm test`

## 6. 安全、权限与分支红线（所有接力节点强制遵守）

1. **分支保护**：所有增量开发与状态更新均在 `feat/auto-dev` 推进；**严禁** `git push --force`、`git push -f`、`git push origin --delete`、字面 `git push origin main` 或 `rm -rf /`。
2. **合入条件**：仅当 `.agents/TASKS.yaml` 中所有任务为 `DONE` 且三端全量验证均以退出码 0 通过后，才允许合并回 `main`（`git checkout main && git pull --ff-only origin main && git merge --no-ff feat/auto-dev && git push origin HEAD`）。
3. **不变量铁律**：严守 TPV0107 不变量 I1（Scope 不可提权）、I2（缺省拒绝）、I3（L4 资源规则不可被 L2 短路）、MCP 严禁 passthrough 客户端令牌、严禁操作生产 `~/.peekview/`。
4. **免弹窗规范**：写文件一律用 `write_to_file`，严禁在单条 bash 命令中混入脚本写文件与 `git push` 或包含敏感关键字；`git add/commit/push` 保持极简单独执行。
