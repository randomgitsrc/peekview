# HANDOFF

## 1. 当前进度摘要
- 基于 `main@8b6e5390`（`TPV0107` P8 交付完成）切出开发集成分支 `feat/auto-dev`，并建立 `.agents/` 协调地基。
- 盘点确认：`TPV0107` 已落地四层授权框架与基础 OAuth AS，但距离 Gemini/ChatGPT 真实 OAuth 接入仍有 8 项核心缺口（RFC 9207 `iss`、OIDC 发现别名、RFC 7591 DCR、ChatGPT CIMD、RFC 8707 `resource`→`aud`、Gemini Persistent Refresh、多用户 MCP 下游令牌交换、PRM 子路径及工具 `securitySchemes`/`get_profile`）。
- 已拆解为 `T001`–`T012` 共 12 个微任务，全部处于 `TODO`。

## 2. 当前代码库健康度
- **Backend lint**：`ruff check` 通过（0 error）。
- **Backend TPV0107 测试**：64/64 passed（需先构建前端）。
- **Frontend**：`npx vue-tsc --noEmit && npm run build` 通过。
- **MCP Server**：`npm run build && npm test` 332 passed / 6 skipped / 0 failed。

## 3. 关键架构约定与踩坑
- **Python venv 隔离踩坑**：容器默认 `PYTHONPATH` 会污染 venv 导致 `typing_extensions.sentinel` 报错。创建与运行 venv 必须加 `env -u PYTHONPATH`；若缺 venv 模块先装 `python3.11-venv`。
- **前端构建前置**：后端测试若缺少 `frontend-v3/dist/index.html`，`serve_spa_catchall` 不会挂载，导致 4 个 TPV0107 测试失败；先跑前端 build 再跑后端 pytest。
- **严守不变量**：不破坏 `TPV0107` 既有默认行为（如 `client_registration="disabled"` 时不公布 `registration_endpoint`、`refresh_token` 默认仍轮换、MCP 严禁 passthrough 客户端令牌）。

## 4. 下一轮唯一切入指令
- 读取 `backend/peekview/oauth/wellknown.py`、`backend/peekview/oauth/server.py`、`backend/tests/test_tpv0107_wellknown.py`，领取并执行 `T001`（在 `wellknown.py` 增加 `authorization_response_iss_parameter_supported: true` 与 `/.well-known/openid-configuration` 别名挂载，并补齐单测确保不破坏既有 BDD-16/17/19/24）。
