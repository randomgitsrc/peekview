# HANDOFF

## 1. 当前进度摘要
- 基于 `main@8b6e5390` 切出 `feat/auto-dev`，已完成 `.agents/` 地基建设及 M1（`T001`、`T002`）全部开发与验证。
- `T001`：后端新增 `/.well-known/openid-configuration` 发现别名（挂载于 SPA catch-all 之前，任意 `Accept` 均返回 `200 application/json`），并在 AS 元数据公布 `authorization_response_iss_parameter_supported: true`。
- `T002`：后端 `submit_consent` 在 `approve` 与 `deny` 回调中均附带精确匹配 `issuer` 的 `iss` 参数（RFC 9207）。
- 剩余任务：`T003`–`T012`（10 个 `TODO`）。

## 2. 当前代码库健康度
- **Backend lint**：`ruff check` 通过（0 error）。
- **Backend OAuth 测试**：`test_oauth_mcp_compat.py` + `test_tpv0107_*.py` 共 **73/73 passed**。
- **Frontend**：`npx vue-tsc --noEmit && npm run build` 通过。
- **MCP Server**：`npm run build && npm test` 332 passed / 6 skipped / 0 failed。

## 3. 关键架构约定与踩坑
- **Python venv 隔离**：创建与运行 venv 必须加 `env -u PYTHONPATH`（避免容器 `PYTHONPATH` 注入旧 `typing_extensions`）。
- **前端构建前置**：后端测试依赖 `frontend-v3/dist/index.html` 以挂载 `serve_spa_catchall`。
- **CSRF 头名称**：`POST /api/v1/oauth/authorize/consent` 校验的是 `X-CSRF-Token` 与同源 `Origin`（需与部署配置 `issuer_url`/`base_url` 匹配）。
- **免弹窗命令规范**：写文件一律用 `write_to_file`，严禁在 bash 中把 `python3` 写文件与 `git push` 混在同一条命令，也不要在 bash 命令中出现敏感关键字；`git add/commit/push` 保持极简单独执行。

## 4. 下一轮唯一切入指令
- 读取 `backend/peekview/oauth/wellknown.py`、`backend/peekview/oauth/server.py`、`backend/peekview/config.py`，领取并执行 **`T003`**（实现 RFC 7591 `POST /oauth/register` 动态客户端注册端点，并在 `config.oauth.client_registration == "dynamic"` 时于 AS 元数据公布 `registration_endpoint`，同时保证 `disabled` 默认模式下不公布、不影响既有 BDD-16/17）。
