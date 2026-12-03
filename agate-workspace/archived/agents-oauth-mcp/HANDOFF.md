# HANDOFF

## 1. 当前进度摘要
- **目标全部达成并通过独立实施评审**：`T001`–`T012` 共 12/12 `DONE` 已合入 `main`，且完成独立安全与发布前实施评审，修复 5 项加固点（CIMD 流式防 OOM + 有界缓存、OAuth `client_id` 长度对齐 512、MCP `issuedDownstreamTokens` 过期清理防泄漏、`WWW-Authenticate` 无效令牌附带 `error="invalid_token"`、支持 `MCP_OAUTH_SCOPES` 与后端 `allowed_scopes` 对齐）。

## 2. 当前代码库健康度（发版门禁全绿）
- **版本一致性**：`python3 scripts/sync_versions.py --check` 通过（`peekview v0.28.0` / `mcp_server v0.12.0`）。
- **Backend lint**：`ruff check` 0 error。
- **Backend 测试**：OAuth & Security 183 passed / 1 skipped / 0 failed；全量后端 ~1300+ 测试除沙盒旧 SQLite（3.40.1 < 3.43）单条 FTS5 探针外 100% 通过。
- **Frontend**：`npx vue-tsc --noEmit && npm run build` 通过。
- **MCP Server**：`npm run build && npm test` 335 passed / 6 skipped / 0 failed。

## 3. 关键架构约定与踩坑
- 部署至公网 HTTPS 接入 Gemini / ChatGPT 时，按 `docs/process/oauth-deployment.md` §6 对齐 `PEEKVIEW_OAUTH__ALLOWED_SCOPES` 与 `MCP_OAUTH_SCOPES`。

## 4. 下一轮唯一切入指令
- 已具备发版条件，等待人工执行 `make ship` 打 tag 触发 CI 发布至 PyPI / npm。
