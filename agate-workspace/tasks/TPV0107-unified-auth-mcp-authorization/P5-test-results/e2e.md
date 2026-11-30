---
phase: P5
task_id: TPV0107
type: test-results
parent: P2-design.md
trace_id: TPV0107-P5-e2e-20261130
status: passed
created: '2026-11-30'
agent: verifier
failed: 0
prod_touched: false
---

# P5 E2E 测试结果（TPV0107）

> 命令：`E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test`（`gate_commands.P5_e2e`）
> 结果：**15 passed, 0 failed**（exit 0，28.9s），双 project（chromium 桌面 1280×800 + Mobile Chrome 移动档）
> 环境：`make debug-quick`（127.0.0.1:8888，数据隔离 `/tmp/peekview-debug/`），`[PROD_NOT_TOUCHED]`

## BDD 覆盖

| BDD | 用例 | 结果 |
|---|---|---|
| BDD-40 | 已授权应用列表 + 撤销使条数 −1 | PASS |
| BDD-41 | 桌面 1280×800 可达且无溢出 / 移动 390×844 可达 + 触摸目标 ≥44px + 撤销 | PASS（双档） |
| BDD-42 | 同意→有 grant / 拒绝→无 grant；七态经 `data-consent-state` 可观测 | PASS |
| BDD-43 | `/settings` 与 `/oauth/authorize` 双 `Accept` 返回 HTML 而非被当 entry slug | PASS |
| BDD-44 | seed 预置 `client_id='mcp'` → 授权 → `/settings?tab=authorized-apps` 非空态 | PASS |
| BDD-45 | 缺/篡改 CSRF、跨源 Origin 均拒绝且不产生 grant | PASS |

## 截图证据

- `evidences/desktop_1280x800.png`
- `evidences/mobile_390x844.png`

## E2E 期间修复的测试基础设施缺陷（4 项，均为 P3 遗留）

1. **响应键契约不一致**：`listGrantsViaApi` 读 `body.grants`、admin clients 读 `body.clients`，而后端实际返回 `{ items: [...] }` ⇒ 恒为空数组。已改为 `body.items ?? body.grants`（保留旧形兼容）。
2. **并行 project 共享模块级清理队列**：`cleanupQueue` 是模块作用域，两个 Playwright project 在同一 worker 顺序执行，`afterEach` 会撤销**另一个 project 正在使用**的 client（实测 grant 在创建后 0.3s 被撤销）。已加 `resetCleanupQueue()` 于 `beforeEach`。
3. **client id 碰撞**：`Date.now()` 在两个 project 间可落在同一毫秒。已改为 `uniqueSuffix()`（时间戳 + 随机 hex）。
4. **debug 环境未启用 OAuth**：`dev-server.sh` 未注入 `PEEKVIEW_OAUTH__*`，导致 public client 注册被拒、`.well-known` 不注册。已补 `ENABLED/ALLOW_PUBLIC_CLIENTS/ISSUER_URL`。

> 以上 4 项都不是实现缺陷——修复前用真实浏览器手工走查「登录 → 授权 → 同意 → 回调带 code」全流程已成功。它们是测试基础设施与 debug 环境配置的问题。
