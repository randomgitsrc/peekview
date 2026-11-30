---
phase: P4
task_id: TPV0107
type: review
parent: P4-implementation.md
trace_id: TPV0107-P4-review-lead-20261130
agent: review
status: approved
created: '2026-11-30'
reviewed_files: ['P4-review-eng.md', 'P4-review-cso.md']
---

# P4-review — 代码实现评审汇总（TPV0107）

本文件为 P4 阶段专家组长（`review` 角色）的汇总评审结论，**只汇总、不新评**，依据 `P4-review-eng.md`（工程评审，终审轮 r5）与 `P4-review-cso.md`（安全审计，终审轮 r3）形成单一阶段门槛结论。

## 1. 分评审核对

| 分评审 | 角色 | 终审轮次 | 结论 |
|---|---|---|---|
| `P4-review-eng.md` | `review` | r5（`trace_id: TPV0107-P4-review-eng-r5-20261129`） | **approved**，阻塞 0 |
| `P4-review-cso.md` | `cso` | r3（`trace_id: TPV0107-P4-review-cso-r3-20261129`） | **approved**，CRITICAL 0 / HIGH 0 |

两份评审均针对**同一最终实现状态**给出 `approved`，且阻塞项均为 0。

## 2. 单一门槛判定

- **门槛结论**：`status: approved`
- **准入判定**：P4 实现具备进入 P5（技术验证）的就绪度。

## 3. 评审过程中被拦下并修复的实质缺陷（按发现顺序）

P4 是本任务风险最集中的阶段。以下缺陷**全部由独立评审发现**（多数配有可复现证据），并由主 Agent 复核后派单修复：

| # | 缺陷 | 发现者 | 严重性 | 状态 |
|---|---|---|---|---|
| 1 | **L2 授权被完全旁路**：`api/{teams,shares,stars}.py` 从不传递 `Credential`，service 回退到伪造的 `SESSION_JWT` 全权凭证 ⇒ 空 scope OAuth token 可删团队、签发分享链接 | eng 汇总期 | 安全（I1/I2） | 已修 + 13 路由红灯 |
| 2 | **MCP 不校验入站 `at_` token**：伪造 token + 有效 refresh ⇒ 200 并以配置用户身份出站 | eng 评审 B1 | 安全 | 已修（改为严格校验） |
| 3 | **MCP 每请求换取 + refresh 只存内存** ⇒ 并发 `[200,400]`、重启触发整链吊销 | eng 评审 B2 | 功能 | 已修（换取一次 + 缓存 + 单飞 + 落盘） |
| 4 | **MCP 交付物不在任何门禁内**：`test:unit` 未含该测试文件，`ci.yml` 零 MCP 测试 | eng 评审 B3 | 质量门禁 | 已修（目录级 include + CI job） |
| 5 | **CSRF 同源校验可自证绕过**：`allowed_origins` 把请求自身 `Host` 与 `cors_origins` 当可信基准 | cso high-1 | 安全（BDD-45） | 已修（只信部署配置 + fail-closed） |
| 6 | **OAuth 端点零限流 + 死代码**：`limiter.default_limits = [...]` 对 slowapi 无效 | cso high-2 | 安全（DoS） | 已修（5 端点限额 + 删死代码） |
| 7 | **文档把人带进只读 scope 陷阱**：自省端点要求 `API_KEY` 的 scope **等于**全量集合，只读 key 一律 403 ⇒ OAuth 路径静默不可用 | eng 终审 BLOCKER-6 | 功能（文档） | 已修（文档更正 + 后端测试钉住） |
| 8 | **采样盲区**：`capturedMeAuth` / `capturedEntriesAuth` / `capturedRawAuth` 均为 last-wins 标量，静默透传发生在首次时被后续合法调用掩盖 | eng 终审 | 测试有效性 | 已修（全序列断言） |
| 9 | **缺 key 被误报为后端宕机**：配置错误被吞成 503，且零测试覆盖 | eng 终审 | 可运维性 | 已修（500 + 明确文案 + 测试） |

> **第 1、7 项的共同教训**：两者都是"测试全绿但功能/安全实际失效"。第 1 项靠汇总期的**主动交叉核对**发现，第 7 项靠评审**按文档配一遍**发现——都不是既有门禁能自动捕获的。

### 3.1 我方自引入并自我修复的两处

- **`consumed_at` 清理谓词**（cso high-3，我引入）：为修 medium-2（`consent_pending` 无清理）而加的 DELETE 用了 `consumed_at IS NOT NULL`，但"已批准未兑换"的授权码正存活在这样一行 ⇒ **任意用户打开授权页即删光他人未兑换的 code**。已改为 `code_used_at IS NOT NULL`，并加红灯 + 变异验证。
- **自省端点调用方类型**（eng BLOCKER-5，我引入）：首版要求第一方凭证，而 MCP 唯一持有的是 `at_` token ⇒ OAuth 认证路径 100% 不可用。已改为 MCP 配 `pv_` key 作调用方，缺失时快速失败。

## 4. 最终验证证据（主 Agent 亲跑）

| 门禁 | 结果 |
|---|---|
| 后端 `pytest tests/` | **1287 passed / 3 skipped / 0 failed**（exit 0，126s） |
| MCP `npm run test:unit` | **332 passed / 6 skipped（27 文件）**，含 `tpv0107_oauth.test.ts` 22 用例 |
| MCP `npm run build` / `tsc --noEmit` | exit 0 |
| 前端 `make test-frontend` | **1550 passed / 4 skipped（131 文件）** |
| `make lint`（ruff） | exit 0 |
| `make typecheck`（vue-tsc） | exit 0 |
| L2 旁路专项 | 空 scope token：teams PATCH/DELETE、shares POST、stars GET **全 403**；仅 read scope 写操作 403 / 读 200；SESSION_JWT 对照正常 |
| 伪造 `at_` token | **401**（修复前 200），且与真实 token 可区分 |

## 5. 移交给 P5/P6/P7 的必办项

**P5（技术验证）注意**
- 跑全量 pytest **不要并发**：`test_cli_remote.py:22` 用固定端口 `18888+gwN`，两进程同跑必撞端口（表现为 `TestCLIRemoteDelete` Connection refused 假阳性）。串行跑 0 failed。
- `gate_commands.P5_e2e` 需 `make debug-start` 在线；`dev-server.sh` 已注入 `PEEKVIEW_SERVER__BASE_URL=http://127.0.0.1:$PORT`（授权确认的同源基准依赖它）。

**P6（验收）注意**
- `P2 §6 #16`（BDD-44 可执行）的前置已就位：`seed-debug.py` 会预置 `client_id='mcp'`，`docs/process/oauth-deployment.md` §3.2 给出完整授权链步骤。
- MCP OAuth 端到端需要 `PEEKVIEW_API_KEY`（全权限 `pv_` key），否则首个请求 500。

**P7（一致性检查）登记的偏差与债务**
- `[DESIGN_GAP]` 共 9 条（`b8` 4 条 / `b10` 3 条 / `b13` 1 条 / `mcpfix` 1 条），须逐条转抄并配对 `[DESIGN_GAP_REVIEWED:]`。
- 既有测试契约更新 6 项（`test_share_team.py` / `test_t082_dedup.py` / `test_entry_service.py` ×3 / `test_fts_content.py` ×3 / `test_datetime_naive_compat.py` / 4 处 P3 测试构造修正），须记 `[DEVIATION]`。
- 保留未修的遗留项（均为既有缺陷或需产品决策）：`allow_local` 旁路（Q15 已裁决不纳入）、`add_dirs` 目录级 allowlist（low-7，既有）、`share` 对 archived entry 返正文（medium-4，既有）、scope 存在性 oracle（medium-1，已收窄至写路径）、AS 签名密钥共用（medium-3，已文档化）。

## 6. 结论

P4 实现通过独立工程评审与安全审计的双重**终审**：阻塞 0、CRITICAL 0、HIGH 0。三端测试全绿，lint/typecheck 通过，安全面（I1/I2/I3、MCP 不 passthrough、CSRF 双防线、端点限流）均经变异验证确认有实质性守护。
