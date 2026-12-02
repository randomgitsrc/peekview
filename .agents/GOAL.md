# GOAL: PeekView MCP OAuth 2.1 适配 Gemini 与 ChatGPT 远程接入

## 1. 北极星目标

在 `TPV0107` 已落地的四层授权体系（L1 认证 / L2 凭证与 Grant 限制 / L3 用户权限 / L4 资源决策）基础上，补齐 **Google Gemini（Connected Apps / Custom MCP）** 与 **OpenAI ChatGPT（Plugins / Custom MCP）** 所需的完整 OAuth 2.1 协议与多用户 MCP 适配能力，使远程部署的 `peekview-mcp` 能够直接作为 OAuth 2.1 受保护 MCP 服务器接入 Gemini 与 ChatGPT，同时 100% 保持现有 `pv_` API Key、本地单用户模式、以及全部既有 TPV0107 BDD 测试向后兼容。

## 2. 现状盘点与核心差距（基于 `main@8b6e5390`）

| 编号 | 差距项 | 影响平台 | 目标状态 |
|------|--------|----------|----------|
| G1 | 缺少 RFC 9207 `iss` 授权回调参数与 `authorization_response_iss_parameter_supported` | ChatGPT | AS 元数据声明 `true`；`approve`/`deny` 回调均附带精确匹配 `issuer` 的 `iss` |
| G2 | 缺少 `/.well-known/openid-configuration` 发现别名 | Gemini / ChatGPT | 提供兼容发现端点（在 SPA catch-all 之前挂载，任意 `Accept` 均返回 `200 application/json`） |
| G3 | 缺少 RFC 7591 动态客户端注册（DCR） | Gemini（必需）/ ChatGPT | `client_registration="dynamic"` 时开放 `POST /oauth/register` 并在 AS 元数据公布 `registration_endpoint` |
| G4 | 缺少 CIMD（Client ID Metadata Documents） | ChatGPT（首选） | 支持 HTTPS URL 作为 `client_id`（SSRF 防护 + 缓存 + 校验）并在元数据公布 `client_id_metadata_document_supported: true` |
| G5 | 缺少 RFC 8707 `resource` 参数透传与 `aud` 绑定 | ChatGPT / MCP 2025-11-25+ | 授权码与令牌流程支持 `resource` 并绑定至访问令牌 `aud`；前端授权页透传 `resource` |
| G6 | Refresh Token 仅支持强制轮换，冲突 Gemini Persistent Linking | Gemini | 支持配置/客户端级 `persistent` 模式（延长原 RT 有效期并返回同一 RT），默认保持 `rotate` |
| G7 | MCP Server OAuth 模式仅支持单用户预置 Refresh Token | Gemini / ChatGPT 多用户 | 后端新增第一方受保护令牌交换端点；MCP Server 按入站用户动态换取并短期缓存下游 `aud=peekview-api` 令牌（无 passthrough） |
| G8 | MCP PRM 路径插入与 ChatGPT 工具/Profile 协议细节不足 | ChatGPT / MCP 规范 | 支持 `/.well-known/oauth-protected-resource/mcp`、完善 `WWW-Authenticate`、为工具声明 `annotations` & `_meta.securitySchemes`、提供 `get_profile`（`_meta["openai/profile"]: true`） |

## 3. 最终验收标准（DoD）

1. **协议发现**：PeekView AS 与 MCP Server 均满足 RFC 8414 / RFC 9728（含 `/mcp` 路径插入） / RFC 9207；任意 `Accept` 头均返回 `200 application/json`。
2. **客户端注册**：同时支持管理员预注册、RFC 7591 DCR（`dynamic` 模式）、以及 HTTPS CIMD（ChatGPT）。
3. **授权与令牌**：PKCE S256 强制；RFC 8707 `resource` → `aud` 校验生效；支持 `rotate` 与 Gemini `persistent` 两种 Refresh 策略；`revoke` 立即生效。
4. **多用户远程 MCP**：两个不同用户（如 Alice、Bob）分别通过 OAuth 获取各自 `at_` 令牌后，均可同时调用同一远程 `peekview-mcp` 实例，严格隔离各自数据权限且不向后端透传原始客户端令牌。
5. **全量绿灯**：
   - 后端：`env -u PYTHONPATH backend/.venv/bin/ruff check backend/peekview/ backend/tests/` 退出码 0
   - 后端：`cd backend && env -u PYTHONPATH .venv/bin/pytest tests/ -q` 全量通过
   - 前端：`cd frontend-v3 && npx vue-tsc --noEmit && npm run build` 退出码 0
   - MCP：`cd packages/mcp-server && npm run build && npm test` 全量通过
   - 文档：`docs/process/oauth-deployment.md` 与 `CHANGELOG.md`（`[Unreleased]`）同步更新。

## 4. 技术栈与核心命令

- **Backend**：Python 3.11 + FastAPI + SQLModel + SQLite（WAL+FTS5）+ Authlib + python-jose
  - 环境初始化（必须隔离 `PYTHONPATH`）：`cd backend && env -u PYTHONPATH python3 -m venv .venv && env -u PYTHONPATH .venv/bin/pip install -e ".[test]" ruff`
  - Lint：`env -u PYTHONPATH backend/.venv/bin/ruff check backend/peekview/ backend/tests/`
  - Test：`cd backend && env -u PYTHONPATH .venv/bin/pytest tests/test_tpv0107_*.py -q`
- **Frontend**：Vue 3 + TypeScript + Vite
  - Typecheck & Build：`cd frontend-v3 && npx vue-tsc --noEmit && npm run build`
- **MCP Server**：Node.js ≥18 + TypeScript + Express + `@modelcontextprotocol/sdk` + Vitest
  - Build & Test：`cd packages/mcp-server && npm run build && npm test`

## 5. 安全、权限与分支红线（所有接力节点强制遵守）

1. **分支保护**：所有增量开发与状态更新均在 `feat/auto-dev` 推进；**严禁** `git push --force`、`git push -f`、`git push origin --delete`、字面 `git push origin main` 或 `rm -rf /`。
2. **合入条件**：仅当 `.agents/TASKS.yaml` 中所有任务为 `DONE` 且三端全量验证均以退出码 0 通过后，才允许合并回 `main`（`git checkout main && git pull --ff-only origin main && git merge --no-ff feat/auto-dev && git push origin HEAD`）。
3. **不变量铁律**：严守 TPV0107 不变量 I1（Scope 不可提权）、I2（缺省拒绝）、I3（L4 资源规则不可被 L2 短路）、MCP 严禁 passthrough 客户端令牌、严禁操作生产 `~/.peekview/`。
4. **免弹窗与权限白名单**：仅使用标准无交互命令（`git clone/fetch/pull/checkout/add/commit/push/merge`、`python3`/`pytest`/`ruff`、`npm`/`npx`/`vitest`），禁止调用需要人工弹窗确认的敏感操作或将凭据硬编码进仓库文件。
