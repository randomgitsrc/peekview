---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b11.md
trace_id: TPV0107-P4-progress-b11-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b11-mcp
prod_touched: false
---

# P4-progress-b11 — b11-mcp 实现进展

> `[PROD_NOT_TOUCHED]` 仅创建/修改 `packages/mcp-server/src/**` 下文件（7 个）及本进展文件，未修改任何测试文件（含 `tpv0107_oauth.test.ts` / `package.json`）或 Python 源码，未触碰 `:8080` / `~/.peekview/` / pipx。

## 1. 上游阅读与未验证断言核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b11.md`、`P2-design.md`（§1.1 M1/M5、§2 Q5/Q6/Q7/Q12、§4）、`P3-test-cases-mcp.md`。
- 已读 `packages/mcp-server/tests/tpv0107_oauth.test.ts`（732 行 / 16 用例）、`tests/server.test.ts`、`tests/client.test.ts`、`tests/config-merge.test.ts`、`tests/config.test.ts`、`tests/cli-config.test.ts`、`tests/t070-server-health.test.ts`、`tests/health.test.ts`。
- 已读 `packages/mcp-server/src/{server,client,config,index,types}.ts`、`src/config/{file,merge}.ts`、`src/tools/{utils,getEntry,listEntries,deleteEntry,createEntry}.ts`、SDK `client/auth.d.ts` 与后端 `backend/peekview/security/credential.py`（核实单源前缀 `pv_` / `at_` 与 JWT 3 段正则）。
- **未验证断言核实（token exchange 端点与参数形态）**：
  - `P2-design.md` §2 Q6 裁决采用标准 **`refresh_token` grant**（非 RFC 8693 `token-exchange`）。
  - `tpv0107_oauth.test.ts` `setupDownstreamOAuthMocks` 精确 mock `GET /.well-known/oauth-authorization-server`（`grant_types_supported: ['authorization_code', 'refresh_token']`，`token_endpoint: "${BASE_URL}/oauth/token"`）与 `POST /oauth/token`（非 `/api/v1/oauth/token`），返回 `access_token`、`refresh_token`、`expires_in`、`scope`。两者在路径与 grant 类型上**一致**。
  - **对后续 `b7`/`b8` 对齐说明**：`POST /oauth/token` 需支持 `grant_type=refresh_token`（含 `refresh_token`、`client_id`、可选 `client_secret`）签发 `aud=peekview-api` 的下游 token 并支持 refresh token rotation；若生产环境 MCP Server 需同时校验第三方 MCP Client 送入的 `at_` token 本身（而非仅依赖下游 `refresh_token`），建议在 `b7`/`b8` 保持 `POST /oauth/token` 路径与上述表单契约一致，并按需提供 token introspection 或在换取入口协同校验入站 `at_`。
  - **测试清单说明**：`packages/mcp-server/package.json` 的 `test:unit` 脚本显式列举既有 18 个测试文件（未含 `tests/tpv0107_oauth.test.ts`）；因本批严禁修改 `src/**` 之外文件，`package.json` 未改动，主 Agent/P5 可视需要将 `tests/tpv0107_oauth.test.ts` 纳入 `package.json`。

## 2. 创建/修改文件摘要
1. `packages/mcp-server/src/credential.ts`（新建）：导出与后端 `credential.py` 同源的 `CREDENTIAL_PREFIXES`（`API_KEY: 'pv_'`、`OAUTH_ACCESS_TOKEN: 'at_'`）与 `classifyAuthorizationHeader` / `classifyCredential`，无歧义识别 `API_KEY`、`OAUTH_ACCESS_TOKEN`、`SESSION_JWT`（3 段 base64url），非法格式/非 Bearer 统一返回 `null` 不降级。
2. `packages/mcp-server/src/oauth-provider.ts`（新建）：实现 MCP SDK `OAuthClientProvider` 接口的 `PeekViewOAuthClientProvider`（`clientInformation`、`tokens`、`saveTokens`、`redirectToAuthorization` 及 `saveClientInformation`、`saveCodeVerifier`、`codeVerifier`、`invalidateCredentials`）。
3. `packages/mcp-server/src/config/file.ts`（修改）：`ConfigFileData` 增加可选 `oauth` 配置段（`enabled` / `client_id` / `client_secret` / `refresh_token` / `issuer_url`）。
4. `packages/mcp-server/src/config/merge.ts`（修改）：`MergedConfig` 与 `mergeConfig` 解析 `MCP_OAUTH_ENABLED` 等配置，`oauthEnabled` 默认显式为 `false`。
5. `packages/mcp-server/src/client.ts`（修改）：接入 `PeekViewOAuthClientProvider` 与下游 token exchange（发现 `/.well-known/oauth-authorization-server` 并回退 `${baseUrl}/oauth/token`，`POST /oauth/token` `grant_type=refresh_token` + refresh rotation）；`validateToken` 与 `request()` 严禁透传客户端原始 `at_` token 至 `/api/v1/auth/me` 或 `/api/v1/*`，并保留 `pv_` 兼容与 401/403/404 `PeekViewApiError` 透传。
6. `packages/mcp-server/src/server.ts`（修改）：保持仅使用 `StreamableHTTPServerTransport`（零 `StdioServerTransport`）；`authenticate` 接入 `classifyAuthorizationHeader`；`oauthEnabled=true` 时注册 `GET /.well-known/oauth-protected-resource`（RFC 9728）并在 401 响应携带 `WWW-Authenticate: Bearer resource_metadata="..."`，接受合法 `at_`（存储换取后的下游 token 至 `SessionContext.userToken`）与 `pv_`，拒绝 `SESSION_JWT` 与伪造/非法 token；`oauthEnabled=false` 时关闭 PRM 且完整保留既有 `pv_` 行为。
7. `packages/mcp-server/src/index.ts`（修改）：`serve` 命令初始化 `PeekViewClient` 时传入 `oauthEnabled` / `oauthClientId` / `oauthClientSecret` / `oauthRefreshToken` 配置。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npm run build`：exit 0，TypeScript 编译 0 error，产出 `dist/`。
- `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npm run test:unit`：18 files passed, **278 passed (278)**，0 failed。
- `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npx vitest run tests/tpv0107_oauth.test.ts`：1 file passed, **16 passed (16)**，0 failed。
- 附加既有单测（`tests/t070-server-health.test.ts`、`tests/client-source-header.test.ts`、`tests/list-entries-status.test.ts`）：3 files passed, 18 passed (18)。
