---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b5.md
trace_id: TPV0107-P4-progress-b5-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b5-converge-files-share
prod_touched: false
---

# P4-progress-b5 — b5-converge-files-share 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定只修改 `backend/peekview/api/files.py`、`backend/peekview/services/share_service.py` 及本进展文件，不修改 `entry_service.py`、`entries.py`、`api/shares.py` 或任何测试文件。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b5.md`、`P2-design.md`（`<AUTHZ-SPEC>`、`§1.1 M2`、`§2 Q3/Q14/Q16`、`§4 files_to_read [b5]`、`§6`、`§8`）。
- 已读 `backend/peekview/security/{credential,grant_model,credential_limit,user_permission,resource_policy,access_decision}.py` 与 `backend/peekview/auth.py`、`backend/peekview/api/_shared.py`。
- 已读 `backend/peekview/api/files.py`、`backend/peekview/services/share_service.py`、`backend/peekview/api/shares.py`、`backend/peekview/api/entries.py`、`backend/peekview/services/entry_service.py`。
- 已读 5 个目标测试文件：`test_file_service.py`、`test_entry_file_order.py`、`test_raw_api.py`、`test_share_access.py`、`test_share_security.py`，以及 `test_tpv0107_access_decision.py` / `test_tpv0107_fitness.py` / `test_share_team.py`。
- **未验证断言核对（`api/shares.py` vs `share_service.py`）**：
  - `api/shares.py` 不在 `b5` 输出列表内，其 3 个路由（`POST /{slug}/shares`、`GET /{slug}/shares`、`POST /{slug}/shares/revoke`）均使用 `current_user: User = Depends(require_auth)` 并仅向 `share_service.create_share` / `list_shares` / `revoke_shares` 传入 `current_user_id` 和 `is_admin`（不传 `request` 或 `credential`）。
  - 同时 `test_share_team.py:59` 直接调用 `share_service.create_share(slug=..., current_user_id=..., expires_in="7d")`（无 `credential` 参数）。
  - **核对结论（已读 `api/shares.py:18-67` 确认）**：`api/shares.py` 不在 `b5` 输出列表内（严格未修改）。`share_service.py` 的 `create_share` / `list_shares` / `revoke_shares` 保持原签名（`current_user_id`、`is_admin`）并新增可选参数 `credential: Credential | None = None`；未传 `credential` 时通过 `_fallback_credential(session, current_user_id, is_admin=is_admin)` 构造 `SESSION_JWT` 兼容凭证再走 `decide()`，传入真实 `Credential` 时先校 `decide(credential, "share", None)` 再校资源档，确保 `api/shares.py` 与 `test_share_team.py:59` 现有调用完全兼容，同时为后续接入路由层 `request.state.credential`（如 `b10` 或 `api/shares.py` 透传）预留接口。

## 2. 实现摘要
1. **`backend/peekview/api/files.py`**：
   - 将全部 6 处 `get_current_user`（`import`、`/files/{file_id}`、`/files/{file_id}/content`、`/files/{file_id}/render`、`resolve_entry_raw` 直接调用、`/{slug}/raw`）全部收敛为 `resolve_principal`（`Depends(resolve_principal)` 及 `resolve_entry_raw` 在直接调用时调用 `resolve_principal(request)`）。
   - 新增统一决策解析辅助函数 `_resolve_entry_access()`，替换原 `_resolve_entry()` 与 `resolve_entry_raw` 内联 `:506-518` 复合 L4 条件块：
     - 保留 `MASTER_KEY` 实例级旁路（`_is_global_api_key_auth`）；
     - 先执行 `decide(principal, "read", None)` + `raise_for_decision(..., ResourceKind.ENTRY)` 拦截 L3（401）与 L2（403）；
     - 构造含 `is_team_member` / `is_team_owner` / `has_live_star` 的 `Resource.for_entry()` 调用 `decide(principal, "read", resource)`，实现 `admin_domain`（非成员 team entry 对 admin 返 404）与 `archived` 状态档一致性；
     - L4 拒绝且非「已登录用户访问 team entry」（防枚举 BDD-2 / R11）时，`?share=` 与 `peekview_share_{slug}` cookie 通道均经 `EntryShareAdapter` 构造 `SHARE_TOKEN` / `SHARE_COOKIE` 凭证后走 `decide()` + `raise_for_decision()`。
2. **`backend/peekview/services/share_service.py`**：
   - 将 `create_share`、`list_shares`、`revoke_shares` 三处散写 `if not is_admin and entry.owner_id != current_user_id` 全部收敛至 `decide(cred, "share", Resource.for_entry(entry))` + `raise_for_decision(decision, ResourceKind.ENTRY, message=f"Entry not found: {slug}")`。
   - Q16 / R11 一致性：`Entry` 的 `share` 档仅含 `owner` 与 `admin_domain`（不含非成员 team entry 的 admin 短路）。
   - `verify_share_token` 与 `verify_share_cookie` 改由 `GrantLifecycle.check(EntryShareAdapter(share)) == GrantState.ACTIVE` 执行统一生命周期判定（保留 `view_count + 1` 原子计量副作用）。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_file_service.py tests/test_entry_file_order.py tests/test_raw_api.py tests/test_share_access.py tests/test_share_security.py -q`：**68 passed（exit 0）**。
- `cd /home/kity/oclab/peekview && timeout 180s make lint`：本批刚改完时实跑 **`All checks passed!`（exit 0）**；最终复跑时因并行 `b4` 已修改 `backend/peekview/api/entries.py` 存在 2 处 `F401` 未使用导入导致全仓 `make lint` exit 2（`b5` 严禁修改 `entries.py`），针对本批文件实跑 `.venv/bin/ruff check peekview/api/files.py peekview/services/share_service.py` 为 **`All checks passed!`（exit 0）**。
- 扩展回归实跑（`test_t082_di.py`、`test_t082_dedup.py`、`test_t054_e_share_sql.py`、`test_share_create.py`、`test_share_list.py`、`test_share_revoke.py`、`test_share_cookie.py`、`test_star_visibility.py`、`test_content_type.py`、`test_html_render.py`、`test_raw_share_purify.py`）：**134 passed（exit 0）**。
- 隔离临时库运行时实测（OAuth 缺 `read` scope 403 / 无效 `at_` 401 / `read` scope 200 / admin 非成员 team entry 404 / R11 admin+`?share=` 404 / `ShareService` Q16 与 L2 `ForbiddenError`）：**`ALL_B5_RUNTIME_CHECKS_PASSED`（exit 0）**。
- 严格未修改 `entry_service.py`、`entries.py`、`api/shares.py`、`test_share_team.py` 或任何测试文件（`[PROD_NOT_TOUCHED]`）。
