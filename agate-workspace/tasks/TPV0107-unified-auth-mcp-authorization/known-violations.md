---
task_id: TPV0107
generated_by: main-agent
---
# 维护性反模式登记

> **语义边界**：本文件登记**本次任务 diff 引入的**维护性反模式（god-file 跨越 / fuzzy-boundary
> 新增行），与 known-failures.md（登记预存失败）语义相反——这里登记的是"本任务自己造成的"问题。
>
> 检测命令：`python3 /home/kity/.agate/v0.83.4/agate/scripts/check-maintainability.py $TASK_DIR`
> 检测结果：`god_file_count: 2` / `fuzzy_boundary_count: 0`

## 本次引入的反模式

| # | 文件 | 反模式类型 | 违规详情 | 理由 | P4 评审确认 |
|---|------|-----------|---------|------|------------|
| 1 | `backend/peekview/oauth/store.py` | god-file 跨越 | `before=0 after=1124 threshold=1000`（本任务新建文件，一次成型 1124 行） | 该文件承载 Authorization Server 的**全部有状态存储**：四张 AS 表（client / grant / token / consent-pending）的读写、PKCE 授权码 CAS 消费、refresh 轮换与重放整链吊销、`at_` 令牌的四层严格校验与 scope 交集。这些操作共享同一个 `Engine` + 会话管理 + 序列化约定，按表拆文件会迫使 `grant ↔ token ↔ client` 的**原子链式操作**跨模块组合，反而放大"改一处漏一处"的风险（本任务 P4 期间已经出现过一次「清理谓词选错字段导致跨用户删码」，正是因为这类操作必须在同一处看清）。**后续拆分建议**：如继续增长，可按"读取路径（resolve/query）"与"写入路径（create/consume/rotate/revoke）"二分，并把四表各自的 ORM 适配抽到 `oauth/models_adapter.py`，保持链式操作仍在同一模块内。 | 是 |
| 2 | `packages/mcp-server/tests/tpv0107_oauth.test.ts` | god-file 跨越 | `before=732 after=1045 threshold=1000`（本任务在该文件追加 313 行） | 该文件是 BDD-33/34/35/36/37 的**唯一证据载体**（22 个用例），本就接近阈值；本次新增的是 B1（入站 token 校验、身份比对）、B2（换取一次/单飞/落盘复用）、loud-failure（缺 key ⇒ 500）三组回归，以及"忠实 mock"改造。拆分会割裂 `setupDownstreamOAuthMocks` 这一共享夹具（详见下方风险）。**后续拆分建议**：按 BDD 编号分组拆为 `tpv0107_oauth.streamable.test.ts`（BDD-33/36/37）与 `tpv0107_oauth.passthrough.test.ts`（BDD-34/B1/B2），并把 mock 夹具提取到 `tests/fixtures/downstream-oauth.ts` 共享——**必须在提取夹具后重新跑一遍变异测试**（M1–M4/M14），否则可能重新打开 last-wins 采样盲区。 | 是 |

> **未拆分的一致理由（两条共同点）**：本任务的这两个文件都属于"**强内聚 + 高耦合链式不变量**"——
> `store.py` 的原子链（轮换/重放/撤销）与测试文件的共享 mock 夹具，拆分会让"必须一起看才能判对"
> 的逻辑分散到多个文件。本任务 P4 期间确实出现过因谓词/采样粒度选错而失效的缺陷（见
> `P4-review.md` §3 第 7–9 项），而这两次修复都是**在同一文件内看全上下文**才定位到的。
> 故本轮选择登记而非拆分，把拆分时机留给后续任务，并要求拆分时必须重跑变异验证。
