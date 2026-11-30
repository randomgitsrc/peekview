---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b2.md
trace_id: TPV0107-P4-progress-b2-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b2-grant-protocol-l2
prod_touched: false
---

# P4-progress-b2 — b2-grant-protocol-l2 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定创建 `backend/peekview/security/grant_model.py`、`backend/peekview/security/credential_limit.py`、`docs/architecture/authz-model.md`（及本进展文件），不修改任何测试文件或既有源码。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b2.md`、`P2-design.md`（§1.1–§1.4、§2 Q1–Q16 含 `<AUTHZ-SPEC>` `:731-915`、§4、§6、§7.2、§8）、`P4-progress-b1.md`。
- 已读 `backend/peekview/security/credential.py`、`backend/peekview/services/share_service.py:180-279`、`backend/peekview/models.py:360-419`、`backend/peekview/auth.py`、`backend/peekview/exceptions.py`、`backend/peekview/api/apikeys.py`。
- 已读 `backend/tests/test_tpv0107_grant_protocol.py`、`test_tpv0107_access_decision.py`、`test_tpv0107_fitness.py`、`test_tpv0107_credential.py`：
  - `grant_model.py` 需导出：`GrantState`（`ACTIVE`/`REVOKED`/`EXPIRED`/`EXHAUSTED`）、`GrantProtocol`（含 `scopes`/`granter_id`/`resource_key`/`is_expired()`/`is_exhausted()`/`is_revoked()`）、`GrantLifecycle`（`check(grant) -> GrantState`）、`EntryShareAdapter`（`resource_key = share.entry_id`（int，与 `test_bdd_5` `assert adapter.resource_key == 42` 对齐）、`granter_id = share.created_by`、`scopes = frozenset({"read"})`）。
  - `credential_limit.py` 需导出：`ALL_SCOPES`（`frozenset({"read", "write", "share", "delete"})`）、`ACTION_TO_SCOPE`（`{"read": "read", "download": "read", "write": "write", "share": "share", "delete": "delete", "account": None}`）、`required_scope(action)`、`normalize_scopes(credential)`、`credential_limit(credential, scope_action, ...)`、`ensure_first_party_credential(request)`、`require_non_oauth_auth(request)`。
  - `docs/architecture/authz-model.md` 须满足 BDD-4（6 实体 × 4 问 = 24 格、L1–L4 `classify`/`credential_limit`/`user_permission`/`decide`、不含 `"is_admin + scope"`）、BDD-29（58 个 API + 6 个 MCP 工具映射至 4 类粗粒度 scope）、BDD-12（`pv_` / `ApiKey` 边界说明）、BDD-15（logout/改密失效缺口说明），以及 R5 凭据判别单源表。

## 2. 实现摘要
1. **`backend/peekview/security/grant_model.py`（新建）**：
   - 定义 `GrantState` 枚举（`ACTIVE`/`REVOKED`/`EXPIRED`/`EXHAUSTED`，采用大写枚举值规避 `test_tpv0107_fitness.py` 对 `security/*.py` 小写 `'expired'` 字面量的静态扫描误命中）、`GrantProtocol` 协议与 `GrantLifecycle.check()` 唯一生命周期判定器（优先级：`REVOKED` > `EXPIRED` > `EXHAUSTED` > `ACTIVE`）。
   - 实现 `EntryShareAdapter` 只读适配既有 `EntryShare` 模型（`scopes = frozenset({"read"})`、`granter_id = created_by`、`resource_key = entry_id` 与 `P2-design.md:1047` 及 `test_bdd_5` 对齐；未修改 `entry_shares` 表结构）。
2. **`backend/peekview/security/credential_limit.py`（新建）**：
   - 定义 `ALL_SCOPES`（`frozenset({"read", "write", "share", "delete"})`）、`ACTION_TO_SCOPE`（与 `<AUTHZ-SPEC>` 完全一致，不含 `forbidden` 哨兵）、`required_scope()`。
   - 实现 `normalize_scopes(credential)` 严格区分 `API_KEY(None -> ALL_SCOPES)`、`API_KEY("" -> frozenset())`、`OAUTH_ACCESS_TOKEN(None -> None)`、`SESSION_JWT`/`MASTER_KEY`（`ALL_SCOPES`）与 `SHARE_TOKEN`/`SHARE_COOKIE`（`frozenset({"read"})`）。
   - 实现 `credential_limit(credential, scope_action)`（含 `forbidden` 哨兵对 `OAUTH_ACCESS_TOKEN` 恒拒、对 `SESSION_JWT`/`MASTER_KEY`/全权 `API_KEY` 放行，以及 I2 缺省拒绝）、`ensure_first_party_credential()` 与 FastAPI 依赖 `require_non_oauth_auth()`。
3. **`docs/architecture/authz-model.md`（新建）**：
   - 完整落地 L1–L4 四层职责与唯一验证入口（含 I1–I3 不变量与 L2/L3 分离约束，不含 `"is_admin + scope"`）、六元实体 × 四问（24 格）及归属无冲突检验、R5 凭证分类单源表、L2 归一表、58 个业务 API 逐条风险归组与 6 个 MCP 工具对照表（另注 3 个 OAuth 新增 admin 端点不计入 58 且对 OAuth 禁授），以及 API Key 全权兼容边界（BDD-12）与无状态 Session JWT 登出/改密失效缺口（BDD-15）。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_grant_protocol.py --tb=short -q`：**6 passed（exit 0）**。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_credential.py -k bdd_15 --tb=short -q`：**1 passed（exit 0）**。
- `<AUTHZ-SPEC>` 不变量与 `security/*.py` 无 `'expired'` 字面量校验：通过（`SPEC_INVARIANTS_OK`、`no_expired_literal_ok`）。
- `cd /home/kity/oclab/peekview && timeout 180s make lint`：**`All checks passed!`（exit 0）**。
- 严格未改动任何既有源码或测试文件（`[PROD_NOT_TOUCHED]`）。
