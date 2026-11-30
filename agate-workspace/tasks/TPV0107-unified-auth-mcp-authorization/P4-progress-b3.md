---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b3.md
trace_id: TPV0107-P4-progress-b3-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b3-access-decision-core
prod_touched: false
---

# P4-progress-b3 — b3-access-decision-core 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定创建 `backend/peekview/security/user_permission.py`、`backend/peekview/security/resource_policy.py`、`backend/peekview/security/access_decision.py`（及本进展文件），未修改任何测试文件或既有源码。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b3.md`、`P2-design.md`（`<AUTHZ-SPEC>` `:731-915`、`§2.16.2–2.16.10`、Q12/Q16、Z1–Z4/N10/R11）、`P4-progress-b1.md`、`P4-progress-b2.md`。
- 已读 `backend/peekview/security/{credential,credential_limit,grant_model}.py`、`backend/peekview/models.py`、`backend/peekview/exceptions.py`、`backend/peekview/services/team_membership.py`。
- 已读 `backend/tests/test_tpv0107_access_decision.py`、`test_tpv0107_fitness.py`、`test_tpv0107_credential.py`、`test_tpv0107_grant_protocol.py`：
  - `user_permission.py`：`Authority(ok, scope, user_id)`、`USER_ACTIONS = frozenset(ACTION_TO_SCOPE.keys()) | frozenset({"account"})`（从 `ACTION_TO_SCOPE` 派生，严禁手抄）、`ANONYMOUS_ACTIONS`（含 `allow_anonymous_create` 配置开关适配）、`user_permission(credential, scope_action)`（唯一读取 `is_admin` 之处）。
  - `resource_policy.py`：`ResourceKind` 与 `Resource`（覆盖 `Entry`/`Team`/`ApiKey`/`EntryReadStats`/`Container` 五类及工厂方法）、`KIND_TIER`、`ENTRY_ARCHIVED_TIER`（含 `anonymous_guard`、`live_star`、无 `'expired'` 枚举）、`resource_policy(resource, authority, action, credential)`（0 `is_admin` 引用，只消费 `authority.scope`）。
  - `access_decision.py`：`Decision(allow, failed_layer, reason)`、`DENY_STATUS`、`LAYER_STATUS`、`layer_status`、`raise_for_decision`、`decide(credential, action, resource=None, *, tier=None, allow_anonymous_create=True)`。

## 2. 实现摘要
1. **`backend/peekview/security/user_permission.py`（新建）**：
   - 派生 `USER_ACTIONS` 并实现 `ANONYMOUS_ACTIONS` / `anonymous_actions()` 与 `Authority` 数据类。
   - 实现 `user_permission()`，按匿名动作集、`is_active`、`USER_ACTIONS` / `"forbidden"` 与 `is_admin`（仅决定 `scope ∈ {"ALL", "SELF"}`）四分支求值。
2. **`backend/peekview/security/resource_policy.py`（新建）**：
   - 定义 `ResourceKind` 与 `Resource`（含 `for_entry`/`for_team`/`for_api_key`/`for_read_stats`/`for_container`），严格对照 `<AUTHZ-SPEC>` 实现 `KIND_TIER` 与 `ENTRY_ARCHIVED_TIER`。
   - 完整实现 10 个谓词（`is_public`、`owner`、`team_member`、`team_owner`、`admin_domain`、`grant`、`live_star`、`self_owned` 含 `team_id is None`、`admin_unconditional`、`public_container` 含 `team_id is None`），文件内 `is_admin` 0 命中、无 `'expired'` 字面量。
3. **`backend/peekview/security/access_decision.py`（新建）**：
   - 实现唯一 L4 决策网关 `decide()`，按 `L3 -> L2 -> (resource is None) -> L4` 严格顺序求值（支持 `tier` 覆写与 `ApiKey` `"forbidden"` 哨兵）。
   - 导出 `Decision`、`DENY_STATUS`（404/404/403/404/422）、`LAYER_STATUS`、`layer_status()`（L3→401 / L2→403 / L4→`DENY_STATUS[kind]`）与 `raise_for_decision()`。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_access_decision.py -k "test_bdd_3_ or test_bdd_30 or test_bdd_32 or test_z3" --tb=short -q`：**1 passed, 3 failed**（`test_bdd_3_user_permission_team_owner_and_archived_five_subjects` passed；`test_z3_n10_r11_*` 失败于尚未进入 `b4` 收敛的 `api/entries.py` `?share=` 端点，`test_bdd_30_*` / `test_bdd_32_*` 失败于尚未接入 `b9`/`b10` 的 `no such table: oauth_clients`；该 3 项属下游批次接入范围，核心 `user_permission` / `resource_policy` / `decide` / `Decision` / `DENY_STATUS` 均正常生效）。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_fitness.py tests/test_tpv0107_grant_protocol.py -k "test_bdd_32 or test_bdd_3_security or test_bdd_26 or test_bdd_3_classify or grant_protocol" --tb=short -q`：**10 passed（exit 0）**。
- `<AUTHZ-SPEC>` 纯逻辑全量校验脚本（含 `Container` 4 分支、`archived` 5 主体、`ApiKey` `forbidden`、`Team` 无 `admin_domain`、`EntryReadStats`、`grant`）：**`ALL_PURE_LOGIC_ASSERTIONS_PASSED`**。
- `grep -rn "is_admin" /home/kity/oclab/peekview/backend/peekview/security/resource_policy.py`：**0 命中（exit 1）**。
- `cd /home/kity/oclab/peekview && timeout 180s make lint`：**`All checks passed!`（exit 0）**。
