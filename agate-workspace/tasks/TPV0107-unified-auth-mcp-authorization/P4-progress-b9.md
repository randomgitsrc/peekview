---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b9.md
trace_id: TPV0107-P4-progress-b9-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b9-schema-config
---

# P4-progress-b9 — TPV0107 Schema 与 OAuth 配置实现进展 (`b9-schema-config`)

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b9.md`、`P2-design.md`（§1.1 M3 / §2 Q4/Q9/Q10/Q11 / §4 `files_to_read` / §5 MV-4 / §6 #17）。
- 已核对 `backend/tests/test_tpv0107_credential.py`、`test_tpv0107_grant_protocol.py`、`test_tpv0107_oauth_as.py`、`test_tpv0107_oauth_lifecycle.py`、`test_tpv0107_csrf.py`、`test_tpv0107_wellknown.py`、`test_tpv0107_access_decision.py`、`test_migration.py`、`test_t054_f_migration_comment.py`、`test_config.py`、`test_diagram_config.py`：
  - `PeekOAuth` 挂载至 `PeekConfig.oauth`，默认 `enabled=False`、`issuer_url=""`、`client_registration="disabled"`、`allowed_scopes=["read", "write"]`、`access_token_ttl_seconds=3600`、`refresh_token_ttl_seconds=2592000`、`allow_public_clients=False`、`signing_secret=""`，支持 `PEEKVIEW_OAUTH__*` 环境变量。
  - `ApiKey` 新增可空 `scopes: str | None = None` 列（存量 `NULL` = 全权）。
  - `OAuthClient`、`OAuthGrant`、`OAuthToken`、`OAuthConsentPending` 四表均不设 SQL 外键（`PRAGMA foreign_key_list` 为 `[]`，满足 D1 含义 3 与 BDD-28），`datetime` 列沿用 `now_utc` + `DateTime(timezone=False)`。
  - `init_db` 与 `_run_migrations` 默认 `oauth_enabled=False`，关闭 OAuth 时不创建 OAuth 表（满足 BDD-24），同时保持 `api_keys.scopes` 幂等 `ALTER TABLE ADD COLUMN` 与 `_run_migrations.__doc__` 关键字完整。

## 2. 实现完成与文件改动
- `backend/peekview/config.py`：新增 `PeekOAuth(BaseSettings)`（`env_prefix="PEEKVIEW_OAUTH__"`、正整数 TTL 校验）并挂载至 `PeekConfig.oauth`。
- `backend/peekview/models.py`：`ApiKey` 新增可空 `scopes` 列；新增 `OAuthClient`、`OAuthGrant`、`OAuthToken`、`OAuthConsentPending` 四个 SQLModel 表（均无任何 SQL 外键约束，`user_id` 为普通 `int | None` 列）。
- `backend/peekview/database.py`：定义 `OAUTH_TABLES`；`init_db(..., oauth_enabled=False)` 与 `get_engine(...)` 按开关控制是否创建 OAuth 表；`_run_migrations(engine, oauth_enabled=False)` 幂等执行 `ALTER TABLE api_keys ADD COLUMN scopes TEXT DEFAULT NULL`，并在 `oauth_enabled=True` 时通过 `_ensure_oauth_tables` 幂等创建无外键 OAuth 表及索引。

## 3. 自检实测记录（`[PROD_NOT_TOUCHED]`）
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_migration.py -v` → `14 passed in 0.66s`（exit 0）。
- `cd /home/kity/oclab/peekview && timeout 180s make lint` → `All checks passed!`（exit 0）。
- 额外隔离验证：`test_migration.py` + `test_database.py` + `test_config.py` + `test_diagram_config.py` + `test_t054_f_migration_comment.py` + `test_apikey.py` 全绿；`tmp_path` 实测 `oauth_enabled=False` 零 OAuth 表、`oauth_enabled=True` 四表 `PRAGMA foreign_key_list == []`、旧库 `api_keys` 迁移后 `check_schema` 通过。
- 下游接线备注（属 `b10-main-wiring` 范围）：`main.py:200` 需在 `b10` 中传 `oauth_enabled=config.oauth.enabled` 给 `init_db`。
