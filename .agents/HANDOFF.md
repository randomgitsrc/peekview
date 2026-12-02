# HANDOFF

## 1. 当前进度摘要
- 开发分支 `feat/auto-dev` 已完成 **M1（`T001`–`T002`）** 与 **M2（`T003`–`T004`）**，共 4/12 任务 `DONE`。
- `T003`：新增 RFC 7591 `POST /oauth/register`（`client_registration="dynamic"` 时启用并在 AS 元数据公布 `registration_endpoint`），放行协议 scope `offline_access` 不触发 `scope_forbidden`。
- `T004`：新增 `backend/peekview/oauth/cimd.py` 支持 ChatGPT CIMD（含 SEP-3149 兼容、SSRF 防护、TTL 缓存、upsert 落库至 `oauth_clients` 与管理员 URL 路径吊销 `{client_id:path}`），`cimd_enabled=True` 时公布 `client_id_metadata_document_supported: true`。
- 剩余任务：`T005`–`T012`（8 个 `TODO`）。

## 2. 当前代码库健康度
- **Backend lint**：`ruff check` 通过（0 error）。
- **Backend OAuth 测试**：`test_oauth_mcp_compat.py` + `test_tpv0107_*.py` 共 **76/76 passed**。
- **Frontend**：`npx vue-tsc --noEmit && npm run build` 通过。
- **MCP Server**：`npm run build && npm test` 332 passed / 6 skipped / 0 failed。

## 3. 关键架构约定与踩坑
- **Python venv 隔离**：创建与运行 venv 必须加 `env -u PYTHONPATH`。
- **前端构建前置**：后端测试依赖 `frontend-v3/dist/index.html`。
- **免弹窗规范**：写文件一律用 `write_to_file`（或不含 git 的纯本地补丁），`git add/commit/push` 保持极简单独执行。

## 4. 下一轮唯一切入指令
- 读取 `backend/peekview/models.py`、`backend/peekview/database.py`、`backend/peekview/oauth/store.py`、`backend/peekview/oauth/grants.py`、`backend/peekview/oauth/server.py`，领取并执行 **`T005`**（实现 RFC 8707 `resource` 参数全链路支持，包含 `OAuthConsentPending` 幂等迁移新增 `resource` 列、`consent-context` → `code` → `/oauth/token` 校验并写入 access token `aud`，未传 `resource` 时回退默认 `peekview-api`）。
