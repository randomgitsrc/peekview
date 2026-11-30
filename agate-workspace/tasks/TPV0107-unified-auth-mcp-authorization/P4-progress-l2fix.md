---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-l2fix.md
trace_id: TPV0107-P4-progress-l2fix-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: l2fix
prod_touched: false
---

# P4-progress-l2fix — teams/shares/stars 未透传 Credential 导致 L2 旁路修复

> `[PROD_NOT_TOUCHED]` 仅修改 `backend/peekview/api/{_shared,entries,teams,shares,stars}.py`、
> `backend/peekview/services/star_service.py`，并新增 `backend/tests/test_tpv0107_l2_bypass.py`。
> 未改动 `security/*`、`oauth/*`、任何既有 P3 测试的既有断言。未触碰 `:8080` / `~/.peekview/` / pipx。

## 1. 上游阅读与未验证断言核对

已读：`implementer.md`、`P4-dispatch-context-implementer-l2fix.md`、`P2-design.md` §endpoints 矩阵（`:850-870`）、
`api/entries.py`（`_user_or_master_credential` / `_credential_for_user` 定义与 25 处调用点）、
`services/{team_service,share_service,star_service}.py`、`security/{credential_limit,access_decision,user_permission,resource_policy}.py`。

dispatch 的三条 `## 未验证断言` 逐条核实结果：

| # | 断言 | 核实结论 |
|---|---|---|
| 1 | `star_service.list_starred` / `unstar_batch` 当前签名 | **已读**：`unstar_batch(self, user_id: int, entry_ids: list[int]) -> int`（`:203`）、`list_starred(self, user_id, page=1, per_page=20, star_filter="all")`（`:245`）。二者此前**完全没有** `decide()` 调用（不似 team/share service 有 `cred or _fallback_credential` 骨架），故需新建 fallback。 |
| 2 | teams/shares/stars 是否只有 11 条路由 | **否决，实为 13 条**：teams 8（POST `/teams`、GET `/teams`、GET/PATCH/DELETE `/teams/{slug}`、POST/DELETE members、POST leave）+ shares 3 + stars 2。dispatch 正文的「teams(8)/shares(3)/stars(2)」合计 13 与表格 11 自相矛盾；以**只读源码**为准 = 13。 |
| 3 | `_user_or_master_credential` 提到 `_shared.py` 是否循环导入 | **实测无循环导入**：`_shared.py` 只依赖 `models` / `security.credential`，`api/entries.py` 已从 `_shared` 导入 3 个符号，提取后 `entries.py` 改为从 `_shared` 导入该 helper。已按 dispatch 的「优先提取」分支执行，未留 3 份同构副本。 |

## 2. 改动清单

| 文件 | 改动 |
|---|---|
| `api/_shared.py` | 新增 `_credential_for_user` / `_user_or_master_credential`（由 `entries.py` **原样搬移**，语义零变更：`request.state.credential` 非 share 类即透传，否则回退 session 快照） |
| `api/entries.py` | 仅 import 调整：删本地两份定义、从 `_shared` 导入；删去随之失效的 `SESSION_FULL_SCOPES` import |
| `api/teams.py` | 8 条路由全部 `credential=_user_or_master_credential(request, current_user)` |
| `api/shares.py` | 3 条路由同上 |
| `api/stars.py` | 2 条路由同上 |
| `services/star_service.py` | 新增模块级 `_fallback_credential`（与 team/share service 同构，保留 CLI/内部调用路径）；`list_starred` / `unstar_batch` 增可选 `credential` 形参（默认 `None`，向后兼容）并接入 `decide()` |
| `tests/test_tpv0107_l2_bypass.py` | **新增**（4 个用例，见 §4） |

## 3. 关键行为保真核对

- `SESSION_JWT` 仍 `ALL_SCOPES`（`credential_limit.py:55-56` 未动）⇒ 网页用户行为不变，实测 PATCH teams 200 / GET stars 200；
- `API_KEY(scopes=NULL)` 仍全权（`normalize_scopes` 对 `API_KEY` + `raw_scopes is None` 返回 `ALL_SCOPES`，未动）⇒ BDD-38 兼容；
- `_fallback_credential` 三处均**保留**（team/share/star），CLI 调 `team_service.list_teams(db_user.id)`（`cli.py:638`）路径不受影响；
- 三服务内原有的 `cred = credential or _fallback_credential(...)` 结构**未改写**，本次只是让 `credential` 真正从路由到达。

## 4. P3 测试（新增文件）

`backend/tests/test_tpv0107_l2_bypass.py` — 4 个用例，覆盖 13 条路由：

1. `test_l2_empty_scope_oauth_denied_on_all_13_routes`：空 scope OAuth token 对 **13/13** 路由全 403（I2 缺省拒绝）；先断言同一 token 在 `/auth/me` 返 200，证明 token 本身有效（排除「因 token 无效才 403」的伪绿）。
2. `test_l2_read_scope_denied_on_write_share_delete_allowed_on_reads`：仅 `read` scope 时 10 条写/share/delete 路由全 403、3 条读路由 200（I1：scope 存在但不足也拒；**不是**把读一封了之）。
3. `test_l2_fix_keeps_session_jwt_full_authority`：反向对照——同一用户 SESSION_JWT 走完 teams 创建/读/改名/加成员/成员自退/移除成员/删除 + stars 列表/批量删 + shares 创建/列表/撤销，期望 200/201/204 全中（证明没把正常用户封死）。
4. `test_l2_fallback_credential_path_still_works_for_internal_callers`：不经 HTTP、直接调 service（即 CLI 路径）仍全权；并断言 `star_service._fallback_credential` 返回 `SESSION_JWT` + 四 scope。

scope 归属严格照 `P2-design.md` 的 endpoints 矩阵，非自拟：`GET /teams`、`GET /teams/{slug}`、`GET /stars` = read；teams 写操作 + `DELETE /stars` = write；`DELETE /teams/{slug}` = delete；shares 三条（含 **GET** shares）= **share**（矩阵 `:850-857` 明示，非 read —— 首版测试按 read 期望导致 FAIL，按矩阵更正后 PASS）。

## 5. DESIGN_GAP 声明

[DESIGN_GAP: P2 未规定 `unstar_batch` 的 L2 检查与「空 entry_ids 早退」的相对顺序，实现中将 `decide()` 置于早退之前，使空列表在 scope 不足时同样 403]

- **背景**：`unstar_batch` 原有 `if not entry_ids: return 0` 位于 session 开启之前；P2 只要求「`unstar_batch` 增可选 `credential` 形参接入 `decide()`」，未规定 L2 检查与该早退的相对顺序。
- **采用的决策**：把 `decide()` 移到早退**之前**（仍在 `with Session(...)` 内）。
- **理由**：① 属性一致——同一路由上的 `list_starred` 也必须 L2 检查，若 `DELETE /stars` 在空体时绕过 L2，会出现「只读 token 空体 200 / 非空体 403」的可区分信号，等于给探针开口（违反 I2 的缺省拒绝精神）；② HTTP 层 `StarBatchRemoveRequest.entry_ids` 有 `min_length=1`，该顺序变更对真实请求**不可观测**，仅收紧内部直调。
- **影响面**：`credential=None` 的 CLI 路径行为不变（fallback 为全权，仍返 0）；只有「scope 不足 + 空列表」这一组合由 200 变为 403。

## 6. 自查结果（自查≠gate）

| 检查 | 命令 | 结果 |
|---|---|---|
| 新测试 | `.venv/bin/python -m pytest tests/test_tpv0107_l2_bypass.py -q` | **4 passed**（连跑 3 次稳定） |
| 受影响域回归 | pytest `test_star_api / test_star_review_fixes / test_star_visibility / test_teams_api / test_teams_owner_fail / test_team_visibility / test_share_team / test_share_lifecycle` + 新文件 | **54 passed / 0 failed** |
| 全量 | `.venv/bin/python -m pytest tests/ --tb=no` | **1282 passed, 3 skipped, 0 failed**（142.78s，exit 0） |
| lint | `make lint` | **All checks passed!**（exit 0） |
| 4 个漏洞探针复跑 | 隔离 `create_app` + 真实 `at_` token（空 scope） | teams PATCH **403**、teams DELETE **403**、shares POST **403**、stars GET **403**；对照组 `GET /entries` 403；反向对照 SESSION_JWT PATCH 200 / GET stars 200 |
