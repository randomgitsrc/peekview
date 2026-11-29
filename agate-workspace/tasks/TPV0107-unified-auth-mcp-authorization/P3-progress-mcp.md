---
phase: P3
task_id: TPV0107
type: progress
parent: P2-design.md
trace_id: TPV0107-P3-progress-mcp-20261129
status: done
created: '2026-11-29'
agent: test-designer
domain: mcp
---

# P3 progress — TPV0107（test-designer / MCP Server 域）

## 第一阶段：输入文件与源码直读
- 已读 `test-designer.md`、`P3-dispatch-context-test-designer-mcp.md`。
- 已读 `P1-requirements.md`（§3.9 `BDD-33`–`BDD-37`、§4.2、§5.2）与 `P2-design.md`（Q5/Q6/Q7/Q12/Q13、`b11-mcp`、§1.1 M1/M5、§1.2 Not Modify、§1.3 R5、§6）。
- 已直读 `packages/mcp-server/src/server.ts`、`client.ts`、`tools/index.ts`、`tools/getEntry.ts`、`tools/listEntries.ts`、`tools/deleteEntry.ts`、`tools/createEntry.ts`、`tools/utils.ts`、`config.ts`、`config/merge.ts`、`config/file.ts`、`types.ts`、`index.ts`。
- 已直读现有测试 `tests/server.test.ts`、`tests/client.test.ts`、`tests/setup.ts`、`tests/team-visibility.test.ts` 与 `vitest.config.ts`。
- 已直读 `@modelcontextprotocol/sdk/dist/esm/client/auth.d.ts` 与 `shared/auth.d.ts` 核对 `OAuthClientProvider` 接口与元数据契约。
- 关键发现：
  1. `server.ts:104` 硬编码 `if (!authHeader.startsWith('pv_'))` 拒收 `at_` OAuth token；`server.ts:190` 将原始 `auth.userToken` 放入 `SessionContext`。
  2. `client.ts:39` 与 `client.ts:136` 将 `userToken`/`token` 原样透传至 `Authorization: Bearer ...`；`client.ts:222` (`fetchEntryRaw`) 为无凭证公网抓取（不带 `Authorization`），P2 §1.1 M5 明确不改。
  3. 当前 `packages/mcp-server/src/` 不存在 `credential.ts` 与 `oauth-provider.ts`（`P2-design.md` Q7/Q12/`b11-mcp` 目标模块），`server.ts` 无 `/.well-known/oauth-protected-resource` 与 `WWW-Authenticate` 响应头，且 `package.json` 的 `test:unit` 显式列出文件列表（注意 `tpv0107_oauth.test.ts` 新建后 `npx vitest run tests/tpv0107_oauth.test.ts` 可单独运行，而 `npm run test:unit` 只跑既有列表，不破坏既有 278 项）。
  4. `vitest.config.ts` 设 `fileParallelism: false` 并使用 `setupFiles: ['./tests/setup.ts']`。
  5. 为避免顶层静态 `import` 尚未创建的 `../src/credential.js` 与 `../src/oauth-provider.js` 导致 Vitest 报 `Suite failed to load`（A 类加载错误），必须使用 `fs.existsSync` + 动态 `await import(...)` 检查待建模块存在性与导出符号，确保全部用例收集并产生纯 `AssertionError` 红灯。

## 第二阶段：编写红灯测试与执行自检
- 已编写 `packages/mcp-server/tests/tpv0107_oauth.test.ts`（16 个测试用例，覆盖 BDD-33 至 BDD-37 及 BDD-38 `pv_` 兼容）。
- 下一步动作（执行前记录）：
  1. `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npx vitest run tests/tpv0107_oauth.test.ts`（预期 ~5s，确认 16/16 红灯失败且无 Suite load error）
  2. `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npx vitest run tests/server.test.ts`（预期 ~5s，确认 PASS）
  3. `cd /home/kity/oclab/peekview/packages/mcp-server && timeout 180s npm run test:unit`（预期 ~15s，确认既有 278 项单测 PASS）
- 实跑结果：
  1. `tests/tpv0107_oauth.test.ts`：`16 tests | 16 failed`（exit 1），全部为预期 B 类 `AssertionError` 红灯（0 加载/语法错误）。
  2. `tests/server.test.ts`：`30 passed (30)`（exit 0）。
  3. `npm run test:unit`：`18 passed (18) | 278 passed (278)`（exit 0）。
- 已写 `P3-test-cases-mcp.md`（带合规 frontmatter，含 1:1 BDD-33–37 映射表）。
- 下一步：跑 `check-frontmatter.py` 校验 `P3-test-cases-mcp.md` 与 `P3-progress-mcp.md`（预期 <5s）。
