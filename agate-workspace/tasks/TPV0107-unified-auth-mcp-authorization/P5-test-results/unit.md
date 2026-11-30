---
phase: P5
task_id: TPV0107
type: test-results
parent: P2-design.md
trace_id: TPV0107-P5-unit-20261130
status: done
created: '2026-11-30'
agent: verifier
failed: 0
prod_touched: false
---

# P5 单元测试结果（TPV0107）

> 全部由主 Agent 亲自执行（不采信 subagent 自述）。命令来自 `P2-design.md` 的 `gate_commands`。

## gate_commands 逐条结果

| key | 命令 | 结果 | failed |
|---|---|---|---|
| `P5` | `make test-quick` | exit 0 | **0** |
| `P5_frontend` | `make test-frontend` | exit 0 | **0** |
| `P5_mcp` | `make test-mcp-unit` | exit 0 | **0** |
| `P5_lint` | `make lint` | exit 0 | — |
| `P5_typecheck` | `make typecheck` | exit 0 | — |

## 计数

| 范围 | 计数 |
|---|---|
| 后端 `pytest tests/` | **1287 passed, 3 skipped, 0 failed**（126s） |
| 前端 `vitest` | **1550 passed, 4 skipped, 0 failed**（131 files） |
| MCP `vitest` | **332 passed, 6 skipped, 0 failed**（27 files） |

## 新增的 TPV0107 测试

| 文件 | 用例数 | 覆盖 |
|---|---|---|
| `backend/tests/test_tpv0107_credential.py` | 10 | BDD-6/7/8/9/10/13/14/15/38 |
| `backend/tests/test_tpv0107_grant_protocol.py` | 6 | BDD-4/5/11/12/29/31 |
| `backend/tests/test_tpv0107_access_decision.py` | 10 | BDD-2/3/28/30/32/39/43 + Z1–Z4/N10/R11/C4-C5 |
| `backend/tests/test_tpv0107_fitness.py` | 6 | 架构适应度（零 oauth 于 auth.py、零 is_admin 于 L4、唯一出口） |
| `backend/tests/test_tpv0107_oauth_as.py` | 4 | BDD-23/25/28/24-26-27 |
| `backend/tests/test_tpv0107_oauth_lifecycle.py` | 5 | BDD-20/21/22/24/44 |
| `backend/tests/test_tpv0107_csrf.py` | 8 | BDD-42/45 + 自省端点（第一方专用/全权 scope/跨用户清理回归） |
| `backend/tests/test_tpv0107_wellknown.py` | 10 | BDD-16/17/18/19/43 |
| `backend/tests/test_tpv0107_l2_bypass.py` | 4 | L2 旁路 13 路由 + 反向对照 |
| `packages/mcp-server/tests/tpv0107_oauth.test.ts` | 22 | BDD-33/34/35/36/37 + B1/B2/loud-failure |
| `frontend-v3/src/**/__tests__/*.spec.ts` | 19 | BDD-40/41/42/43/45 组件级 |

## 已知偶发（不构成本任务引入的失败）

- 前端 `make test-frontend` 曾出现 **1 次**偶发失败，连续 3 次复跑均 1550 passed。已如实记录，未发现与本任务改动的关联。
- 并发跑两遍全量 `pytest` 时，`test_cli_remote.py:22` 因固定端口 `18888+gwN` 相撞会报 Connection refused；**串行执行 0 failed**。属探针冲突，非代码失败。
