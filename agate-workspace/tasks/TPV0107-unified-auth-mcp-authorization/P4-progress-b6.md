---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b6.md
trace_id: TPV0107-P4-progress-b6-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b6-converge-team-apikey
prod_touched: false
---

# P4-progress-b6 — b6-converge-team-apikey 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定修改 `backend/peekview/services/team_service.py`、`backend/peekview/services/apikey_service.py`、`backend/peekview/api/apikeys.py`（及本进展文件），未修改任何测试文件、`models.py`、`entry_service.py` 或 `api/teams.py`。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b6.md`、`P2-design.md`（`<AUTHZ-SPEC>`、Z1、X3、N10、`§4 files_to_read` `[b6]`）。
- 已读 `backend/peekview/security/{credential,credential_limit,user_permission,resource_policy,access_decision}.py`、`backend/peekview/models.py`、`backend/peekview/exceptions.py`。
- 已读 `backend/peekview/services/{team_service,apikey_service}.py` 与 `backend/peekview/api/{apikeys,teams}.py`（核实 `models.py` 的 `ApiKeyCreate` 尚未包含 `scopes`，因此在 `api/apikeys.py` 中局部定义 `ApiKeyCreateRequest(ApiKeyCreate)` 承接可选 `scopes`）。
- 已读 `backend/tests/{test_apikey,test_admin_perm,test_tpv0107_access_decision,test_tpv0107_grant_protocol,test_tpv0107_fitness,test_teams_api,test_teams_owner_fail,test_team_visibility,test_team_validation}.py`。

## 2. 实现摘要
1. **`backend/peekview/services/team_service.py`**：
   - 将 `create_team`（`Container`）、`list_teams`（`resource=None`）、`get_team`（`tier="read"`，传 `Resource.for_team(team, is_team_member=is_member)` 满足 N10）、`rename_team`（`write`）、`delete_team`（`delete`）、`add_member`（`write`）、`remove_member`（`write`）、`leave_team`（`action="write", tier="read"`）全部收敛到 `decide()` + `raise_for_decision()`。
   - 保留向后兼容签名，新增可选 `credential: Credential | None = None` 参数；未传时通过 `_fallback_credential()` 从 DB/参数构造 `Credential`，并移除散写 `_assert_owner()`。
   - `Team` 档位不含 `admin_domain`，admin 非成员对他人 team 操作统一返回 404。
2. **`backend/peekview/services/apikey_service.py`**：
   - `verify_api_key` 中在 `session.commit()` 前先 `session.flush()` 再同时 `session.expunge(user)` 与 `session.expunge(api_key)`，消除 `DetachedInstanceError` 同时确保 `last_used_at` 持久化。
   - `create_api_key(..., scopes: list[str] | None = None)` 支持可选限权 scopes（校验 ∈ `ALL_SCOPES`，逗号分隔存库；`None` 存 `NULL` 保持全权兼容，`[]` 存 `""` 表示显式空集）。
   - `revoke_api_key` 收敛到 `decide(cred, "forbidden", Resource.for_api_key(api_key))` + `raise_for_decision(..., ResourceKind.API_KEY)`（L4 拒绝返回 403）。
3. **`backend/peekview/api/apikeys.py`**：
   - 全部 4 个端点（`POST /apikeys`、`GET /apikeys`、`DELETE /apikeys/expired`、`DELETE /apikeys/{key_id}`）将 `Depends(require_auth)` 替换为 `Depends(require_non_oauth_auth)`（Z1 硬约束：阻断 `OAUTH_ACCESS_TOKEN` 与受限 key 返回 403）。
   - 新增局部 `ApiKeyCreateRequest(ApiKeyCreate)` 支持可选 `scopes` 字段；`DELETE /api/v1/apikeys/{key_id}` 将 `request.state.credential` 传入 `service.revoke_api_key()` 走 `decide(credential, "forbidden", Resource(kind="ApiKey", ...))`。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_apikey.py tests/test_admin_perm.py -q`：**42 passed（exit 0）**。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_teams_api.py tests/test_teams_owner_fail.py tests/test_team_visibility.py tests/test_team_validation.py -q`：**24 passed（exit 0）**。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_grant_protocol.py -k "bdd_11 or bdd_12" --tb=short -q`：**2 passed（exit 0）**。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_access_decision.py -k "test_z1 or test_z3" --tb=short -q`：**exit 1（2 failed）**——`test_z1` 失败于尚未落表的 `no such table: oauth_clients`（`b9`/`b10` 负责），`test_z3_n10_r11` 中 N10（team member 200）及 admin 5 项 404 已全部通过，仅停在 R11（`api/entries.py` `?share=`，归 `b4`）。
- 隔离临时库全路径实测（含 `POST /apikeys` `scopes` 校验、`verify_api_key` expunge、`OAUTH_ACCESS_TOKEN` 4 端点 403、`TeamService` L2/L4 判定）：**`ALL_B6_RUNTIME_CHECKS_PASSED`（exit 0）**。
- `cd /home/kity/oclab/peekview && timeout 180s make lint`：**`All checks passed!`（exit 0）**。
