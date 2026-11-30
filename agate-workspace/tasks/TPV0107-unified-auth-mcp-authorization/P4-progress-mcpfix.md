# P4 progress — MCP 侧 3 BLOCKER 修复（p4-mcpfix）

phase: P4
task_id: TPV0107
role: implementer
trace: P4-review-eng BLOCKER-1/2/3

## 改动文件

| 文件 | 摘要 |
|---|---|
| `packages/mcp-server/src/client.ts` | B1 入站 at_ 先经后端校验且 user 一致；B2 换取一次+缓存+单飞+持久化 |
| `packages/mcp-server/src/oauth-provider.ts` | 新增 `stateFilePath` 持久化（0600、原子写、构造时回读），`reloadTokensFromState()` |
| `packages/mcp-server/tests/tpv0107_oauth.test.ts` | 修正 `/auth/me` 固件建模 + 新增 B1×2 / B2×3 回归用例 |
| `packages/mcp-server/package.json` | `test:unit` 改为目录级 include（排除 e2e/integration） |
| `.github/workflows/ci.yml` | 新增 `mcp-test` job（npm ci → build → test:unit） |

## B1 — 入站 at_ token 未校验

根因：`exchangeDownstreamToken(incoming)` 形参只用于一次字符串比较，入站 token 从不验签/查库/比对 user。

修法（评审建议 B）：
1. `authenticateOAuthToken` 先 `fetchUserMe(incomingOAuthToken)` —— 真实后端 `resolve_access_token()`
   严格校验签名/exp/aud/iss/库状态/user.is_active，任意 `at_` 形状串一律 401；
2. 再取下游 grant，比对 `downstreamUser.id === inboundUser.id`，不一致返回 null（→ 401）。

实测（真实后端，非 mock）：`PROBE issued at_ -> 200` / `PROBE forged at_ -> 401` / `PROBE bad-sig at_ -> 401`
（隔离 tmp 数据目录，未触碰生产）。

## B2 — 每请求换取 + 新 refresh 只存内存

修法：
- 缓存：`currentGrant`（含 expiresAt），提前 60s 过期；
- 单飞：`exchangeInFlight` 共享同一次换取，并发不再各换一次；
- 持久化：经 `oauthProvider.saveTokens` 落盘 `~/.peekview/mcp-oauth-state.json`（0600）；
- 跨进程：换取失败时 `reloadTokensFromState()` 重读，用别进程轮换后的新值重试一次。

实测：3 次连续 `/mcp` 请求 **exchangeCount = 1**；并发 2 请求 **statuses [200,200]、exchangeCount = 1**；
重启（新实例读同一状态文件）用 `rt_mcp_downstream_rotated` 而非配置旧值。

## B3 — 门禁看不见 MCP 交付物

`test:unit`：18 个显式枚举 → `vitest run tests --exclude 'tests/{e2e,integration}/**'`。
实测 **27 文件 / 337 用例（26 passed + 1 skipped 需真实服务，6 skipped）**，含 `tpv0107_oauth.test.ts`。
`ci.yml` 新增 `mcp-test` job（Node 22 + npm ci + build + test:unit），YAML 已解析校验。

## 自检结果

- `npx vitest run tests/tpv0107_oauth.test.ts` → **21 passed**
- `npm run test:unit` → **26 passed | 1 skipped (27)**，**331 passed | 6 skipped (337)**，exit 0
- `npm run build` → **exit 0**；`npx tsc --noEmit` → exit 0

## 变异验证（证明测试真的拦得住）

| 变异 | 结果 |
|---|---|
| 还原 B1（去掉入站校验） | **2 failed**（B1-1、B1-2） |
| 还原 B2（去掉缓存+单飞） | **2 failed**（B2-1、B2-2） |
| 整体用 HEAD 版 client.ts + oauth-provider.ts | **5 failed**（B1-1/2、B2-1/2/3） |
| 删掉的既有断言数 | **0**（87 条既有 expect 全部保留，仅行号偏移） |

## 需主 Agent 知悉的判断

[DESIGN_GAP: P3 的 setupDownstreamOAuthMocks 把 /auth/me 固件写成只认下游 token、认不出入站 at_，这是对修复前缺陷的建模。B1 要求入站 at_ 必须能被后端认出，故调整固件使真实签发的 at_ 可解析（伪造串仍 401）；87 条既有断言一条未改，仅行号偏移。]

[DESIGN_GAP: B1 修法（评审建议 B）把"MCP 必须与配置的 refresh token 同属主"变成硬约束。后果：单个 MCP 实例只能服务一个用户（该 refresh token 的属主），多用户部署需每用户独立实例与独立 client 凭证。这是评审 B 方案的题中之义（它换掉的正是"静默以配置用户身份冒充任意调用者"），但属产品级语义，需 P6/P8 在 oauth-deployment.md 与 BDD-36 口径中登记。]

[DESIGN_GAP: 跨进程并发无法完全串行——多实例共享同一 refresh token（蓝绿部署）时，落盘重读 + 重试一次只能收敛不能消除竞态；已在"已知限制"节登记。]

server.ts 未改动（authenticate() 本就正确，漏洞在 client.ts）。index.ts 未改：默认状态路径经 defaultOAuthStatePath() 在 client 内部解析。

## 已知限制

- 跨**进程**并发（多实例共享同一 refresh token，如蓝绿部署）无法完全串行：缓解为落盘重读 + 重试一次；
  多实例场景仍建议每实例独立 client 凭证。
- lint 不可用：`eslint` 不在 devDependencies 且无 `eslint.config.*`（既有问题，非本次引入）；`tsc` 是实际门禁。
