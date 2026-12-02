# HANDOFF

## 1. 当前进度摘要
- 开发分支 `feat/auto-dev` 已完成 **M1（`T001`–`T002`）**、**M2（`T003`–`T004`）** 与 **M3（`T005`–`T007`）**，共 7/12 任务 `DONE`。
- `T005`：后端全链路支持 RFC 8707 `resource` 参数（`oauth_consent_pending`/`oauth_tokens` 幂等迁移新增 `resource` 列，授权码与刷新令牌绑定 `resource` 至 `aud`，且 `aud=<mcp_resource>` 令牌无法直接调用 `peekview-api`）。
- `T006`：前端 `OAuthConsentView.vue` 与 `api/oauth.ts` 透传 `resource` 参数。
- `T007`：新增 `PEEKVIEW_OAUTH__REFRESH_TOKEN_ROTATION=persistent`（默认 `rotate`），在 `persistent` 模式下延长原 RT 有效期并返回同一 RT，适配 Gemini Persistent Linking。
- 剩余任务：`T008`–`T012`（5 个 `TODO`，进入 M4 多用户令牌交换与 M5 MCP Server 适配）。

## 2. 当前代码库健康度
- **Backend lint**：`ruff check` 通过（0 error）。
- **Backend OAuth 测试**：`test_oauth_mcp_compat.py` + `test_tpv0107_*.py` 共 **78/78 passed**。
- **Frontend**：`npx vue-tsc --noEmit && npm run build` 通过。
- **MCP Server**：`npm run build && npm test` 332 passed / 6 skipped / 0 failed。

## 3. 关键架构约定与踩坑
- **Python venv 隔离**：创建与运行 venv 必须加 `env -u PYTHONPATH`。
- **前端构建前置**：后端测试依赖 `frontend-v3/dist/index.html`。
- **免弹窗规范**：写文件一律用 `write_to_file`（或不含 git 的纯本地补丁），`git add/commit/push` 保持极简单独执行。

## 4. 下一轮唯一切入指令
- 读取 `backend/peekview/api/auth.py`、`backend/peekview/oauth/store.py`，领取并执行 **`T008`**（为 `/api/v1/auth/oauth/introspect` 增加可选 `expected_audience` 参数，并新增第一方受保护令牌交换端点 `POST /api/v1/auth/oauth/exchange`，以 `expected_audience` 验签入站 MCP token 后，为同一用户、同一 scope 子集签发短生命周期 `aud=peekview-api` 下游令牌）。
