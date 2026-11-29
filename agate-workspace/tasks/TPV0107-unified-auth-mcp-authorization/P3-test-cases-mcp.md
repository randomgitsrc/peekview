---
phase: P3
task_id: TPV0107
type: test-cases
scope: mcp
batch: b11-mcp
parent: P2-design.md
trace_id: TPV0107-P3-test-designer-mcp-20261129
status: draft
agent: test-designer
created: '2026-11-29'
test_code_dir: packages/mcp-server/tests/
state_marker: '[PROD_NOT_TOUCHED]'
---

# P3 测试用例 — MCP Server 域（TPV0107，`BDD-33`–`BDD-37`）

> 本片段由 MCP 域 `test-designer` 产出，供主 Agent 汇总到 `P3-test-cases.md`。
> `test_code_dir`: `packages/mcp-server/tests/`
> 对应设计批次：`P2-design.md` `b11-mcp`（Q5 / Q6 / Q7 / Q12、`§1.1` M1/M5）

## 状态标记

`[PROD_NOT_TOUCHED]` — 仅新建 `packages/mcp-server/tests/tpv0107_oauth.test.ts` 与本阶段文档；未修改任何 `src/` 生产代码或既有测试（含 `package.json`），未触碰生产 `:8080` / `~/.peekview/` / pipx。测试运行使用 `tests/setup.ts` 自动隔离的临时 HOME 目录与 `msw` HTTP mock。

## 测试文件与用例清单（1:1 映射 `BDD-33`–`BDD-37`）

| # | 测试名（`tpv0107_oauth.test.ts`） | BDD | 被测对象（`P2-design.md`） | 红灯根因（现状未实现点） |
|---|---|---|---|---|
| 1 | `BDD-33-1: src/credential.ts 导出同源 CREDENTIAL_PREFIXES 并无歧义判别 pv_ / at_ / JWT / 非法格式` | BDD-33 | 新建 `src/credential.ts`（`CREDENTIAL_PREFIXES`、`classifyAuthorizationHeader`） | `src/credential.ts` 尚未创建 |
| 2 | `BDD-33-2: POST /mcp 识别并接受 OAuth bearer token (at_ 前缀) 完成 initialize` | BDD-33 | `server.ts` `authenticate()` 接入 `credential.ts` 接受 `pv_` + `at_` | `server.ts:104` 硬编码只认 `pv_` → 401 |
| 3 | `BDD-33-3: POST /mcp 对伪造 at_ token、SESSION_JWT 与非法格式均返回 401 且不静默降级` | BDD-33 | `server.ts` `authenticate()` 判别与不降级拒绝 | `server.ts:104` 尚不能识别 `at_` 为 OAuth 类型 |
| 4 | `BDD-34-1: POST /mcp 调用 list_entries 时出站 /api/v1/entries 与 /auth/me 均不原样转发客户端 at_ token` | BDD-34 | `server.ts:190` + `client.ts:39,136` 下游 token exchange（Q6 `refresh_token` grant） | `server.ts:104` 拒 `at_` + `client.ts` 原样透传 |
| 5 | `BDD-34-2: client.validateToken 对 OAuth token 不直接原样透传至 /api/v1/auth/me` | BDD-34 | `client.ts:136` `validateToken` 换取下游凭证后自校验 | `client.ts:136` 原样发 `Bearer ${token}` |
| 6 | `BDD-34-3: POST /mcp 调用 get_entry (raw) 时出站使用换取的下游凭证，不透传客户端原始 token` | BDD-34 | `client.ts:249,39` `fetchEntryRawAuthenticated` + `request()` | `server.ts:104` 拒 `at_` + `client.ts` 原样透传 |
| 7 | `BDD-35-1: get_entry 遇到后端 L4 拒绝 (404) 时透传拒绝错误且不放行` | BDD-35 | `getEntry.ts` + OAuth 链路错误透传 | `POST /mcp` 拦截 `at_` 返回 401 |
| 8 | `BDD-35-2: list_entries 遇到后端 L2 scope 拒绝 (403) 时透传拒绝错误且不放行` | BDD-35 | `listEntries.ts` + `utils.ts` 403 拒绝透传 | `POST /mcp` 拦截 `at_` 返回 401 |
| 9 | `BDD-35-3: delete_entry 遇到后端 L4 拒绝 (404) 时透传拒绝错误且不放行` | BDD-35 | `deleteEntry.ts` + `utils.ts` 404 拒绝透传 | `POST /mcp` 拦截 `at_` 返回 401 |
| 10 | `BDD-35-4: create_entry 遇到后端 L2 缺 write scope (403) 时透传拒绝错误且不放行` | BDD-35 | `createEntry.ts` + `utils.ts` 403 拒绝透传 | `POST /mcp` 拦截 `at_` 返回 401 |
| 11 | `BDD-36-1: OAuth 启用下无凭证 POST /mcp 返回 401 并携带指向 PRM 的 WWW-Authenticate` | BDD-36 | `server.ts` OAuth 启用时 401 `WWW-Authenticate` challenge | 当前 401 响应无 `WWW-Authenticate` header |
| 12 | `BDD-36-2: GET /.well-known/oauth-protected-resource 返回符合 RFC 9728 的 PRM 元数据 JSON` | BDD-36 | `server.ts` 新增 PRM 端点（`resource` / `authorization_servers` / `bearer_methods_supported` / `scopes_supported`） | 当前返回 404 |
| 13 | `BDD-36-3: src/oauth-provider.ts 实现 SDK OAuthClientProvider 的 4 个核心方法` | BDD-36 | 新建 `src/oauth-provider.ts`（`PeekViewOAuthClientProvider` 实现 `clientInformation` / `tokens` / `saveTokens` / `redirectToAuthorization`） | `src/oauth-provider.ts` 尚未创建 |
| 14 | `BDD-36-4: Streamable HTTP MCP 通过 OAuth 凭证完成 initialize → tools/call 全链路并拿到真实数据` | BDD-36 | Streamable HTTP + OAuth 鉴权 + 下游凭证换取 + 工具结果返回 | `server.ts:104` 拒收 `at_` |
| 15 | `BDD-37-1: 默认配置 OAuth 关闭，且 src/ 仅使用 StreamableHTTPServerTransport（无 StdioServerTransport）` | BDD-37 | `config/merge.ts` `oauthEnabled` 默认 `false` + 源码静态检查无 `StdioServerTransport` | `MergedConfig` 尚无 `oauthEnabled` 字段 |
| 16 | `BDD-37-2: 远程场景可配置启用 OAuth，OAuth 关闭时 pv_ 兼容路径完整工作且无 PRM 副作用` | BDD-37 / BDD-38 | `mergeConfig` 解析 `MCP_OAUTH_ENABLED` + OAuth 关闭时无 PRM 且 `pv_` 200 | `mergeConfig` 尚无 `oauthEnabled` 解析 |

**合计：16 个测试用例，100% 覆盖 `BDD-33`–`BDD-37`（并包含 `BDD-38` `pv_` 兼容回归守护）。**

## 红灯机制说明

- **无顶层静态 import 崩坏**：待建模块 `src/credential.ts` 与 `src/oauth-provider.ts` 均通过 `existsSync` + 动态 `import()` 加载，缺模块时抛出纯 `AssertionError`，不产生 Vitest `Suite failed to load` 错误。
- **P4 同步提示**：`packages/mcp-server/package.json` 的 `test:unit` 脚本显式列举测试文件清单；P3 未改动 `package.json`，P4 实现 `b11-mcp` 后需将 `tests/tpv0107_oauth.test.ts` 纳入 `test:unit` 清单以保证 `make test-mcp-unit` 覆盖该套件。

## 自跑验证记录

- 新测试：`cd packages/mcp-server && timeout 180s npx vitest run tests/tpv0107_oauth.test.ts` → **16 tests | 16 failed**（全部为 B 类红灯 `AssertionError`，0 加载错误）。
- 既有 `server.test.ts`：`cd packages/mcp-server && timeout 180s npx vitest run tests/server.test.ts` → **30 passed (30)**。
- 全量既有单测：`cd packages/mcp-server && timeout 180s npm run test:unit` → **18 passed (18) | 278 passed (278)**，零破坏。
