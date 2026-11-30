---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b4.md
trace_id: TPV0107-P4-progress-b4-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b4-converge-entry
prod_touched: false
---

# P4-progress-b4 — b4-converge-entry 实现进展

> `[PROD_NOT_TOUCHED]` 严格限定修改 `backend/peekview/services/entry_service.py`、`backend/peekview/api/entries.py`、`backend/tests/test_share_team.py`（及本进展文件）。未修改 `api/files.py`、`services/share_service.py`、`services/team_service.py`、`services/apikey_service.py` 或任何 `test_tpv0107_*.py`。

## 1. 上游阅读与契约核对
- 已读 `implementer.md`、`P4-dispatch-context-implementer-b4.md`、`P2-design.md`（`§1.1 M2`、`§1.2/§2 Q14/Q15/Q16`、`<AUTHZ-SPEC>`、`§4 files_to_read [b4]`、`§7.4 C4/C5`）。
- 已读 `backend/peekview/security/{credential,credential_limit,grant_model,user_permission,resource_policy,access_decision}.py` 与 `backend/peekview/auth.py`。
- 已读 `backend/peekview/services/entry_service.py`、`backend/peekview/api/entries.py`、`backend/peekview/api/_shared.py`、`backend/peekview/exceptions.py`。
- 已读测试：`test_entry_lifecycle.py`、`test_share_team.py`、`test_team_visibility.py`、`test_team_validation.py`、`test_star_visibility.py`、`test_entry_service.py`、`test_tpv0107_access_decision.py`、`test_tpv0107_fitness.py`。

## 2. 实现摘要
1. **`backend/peekview/services/entry_service.py`**：
   - 新增 `_fallback_credential()` 兼容直接调用（`cli.py` / `api/files.py` / 既有单测），统一在未显式传入 `credential` 时构造主体凭证。
   - `can_read_entry`（保留原签名）改为委托 `decide(cred, "read", Resource.for_entry(...)).allow`，移除 `if entry.is_public or is_admin:` 短路（`test_tpv0107_fitness.py` 散写正则 0 命中）。
   - `create_entry`（X4 + Z4 + `§7.4 C4/C5`）：
     - 先按 `team_id` 查询 `Team` 记录且不把未知 `team_id` 折叠为 `None`，构造 `Resource.for_container(...)` 调用 `decide(cred, "write", container, allow_anonymous_create=self.config.auth.allow_anonymous_create)`，按 `raise_for_decision` 分层映射状态码（L3→401 / L2→403 / L4→422），并在 `_retry_with_slug_suffix` 透传 `credential` / `is_api_key_auth`。
     - 在 `if slug:` 分支内部实时导入 `import peekview.main as main_mod`，动态派生 `reserved_slugs = frozenset(main_mod.FRONTEND_ROUTES) | {"api", "users", "health"}`（无顶层循环导入、无缓存，支持 `monkeypatch`），命中抛出 `InvalidSlugError`（400）；随机生成 slug（`slug is None`）不拦截。
   - `get_entry`：收敛 `archived` 与非 `archived` 全部检查到 `decide(cred, action, Resource.for_entry(..., is_team_member=..., is_team_owner=..., has_live_star=...), tier=tier)` + `raise_for_decision(..., ResourceKind.ENTRY)`。
   - `list_entries`：入口通过 `decide(cred, "read", None)` 校验 L3/L2；`team=<slug>` 移除 `is_admin` 旁路；`elif is_admin:`（非 `archived`）收紧为 `Entry.team_id.is_(None) | team_visible_expr(effective_user_id)`，使非成员 admin 在列表视图同样遵循 `admin_domain`（`archived` 保持 `admin_unconditional`）。
   - `update_entry`：移除 `:806/808/813` 三处散写检查，收敛到 `decide(cred, "write", Resource.for_entry(entry))` + `raise_for_decision(..., ResourceKind.ENTRY)`。
   - `delete_entry`（Q15 硬边界）：**完整保留 `allow_local` 形参与 `:993 if allow_local: return self.delete_entry_by_api_key(slug)` 早退分支**、`is_api_key_auth` 早退及 `effective_user_id is None` 早退；将 `:1010/1015/1017` 三连判收敛到 `decide(cred, "delete", Resource.for_entry(entry))`。
2. **`backend/peekview/api/entries.py`**：
   - 新增 `_credential_for_user()` 与 `_user_or_master_credential()`，将 `request.state.credential` 透传给 `entry_service` 各方法。
   - `_share_cookie_allowed_for_user`（原 `:47`）收敛到 `decide(cred, "read", Resource.for_entry(...)).allow`（移除 `current_user.is_admin` 短路）；`_check_share_cookie` 对已登录主体先核对 L3/L2 并结合 `EntryShareAdapter` + `GrantLifecycle` + `decide(share_cred, "read", grant_resource)` 校验。
   - `GET /{slug}`（`?share=` 分支）使用 `decide(user_cred, "read", resource)` 做普通访问优先判定（L3/L2 失败直接映射 401/403），保留并实现 **R11**（非成员 admin + `?share=` team entry 返 404），随后通过 `EntryShareAdapter` + `GrantLifecycle` + `decide(share_cred, "read", grant_resource)` 完成 share 授权校验；`include_read_stats` 改用 `decide(..., Resource.for_read_stats(entry)).allow`。
   - `GET /{slug}/reads`（原 `:392`）收敛到 `decide(cred, "read", Resource.for_read_stats(entry))` + `raise_for_decision(..., ResourceKind.ENTRY_READ_STATS)`（admin 仍 200）。
   - `POST /entries`、`GET /entries`、`PATCH /{slug}`、`DELETE /{slug}`（保留 `no_server_auth` 与 `allow_local` 原样）、`POST /{slug}/star`（`action="write", tier="read"`）、`DELETE /{slug}/star`（已有星标时先用 `decide(cred, "write", ..., tier="read")` 守 L3/L2 并保留 N9 退星能力；无星标时校验 `action="write", tier="read"`）、`GET /{slug}/download`（`action="download"`）全部完成收敛。
3. **`backend/tests/test_share_team.py`（受 Q16 影响的既有测试同步更新，待 P7 记 `[DEVIATION]`）**：
   - `TestBdd11::test_bdd_11_owner_and_admin_create_share_for_team_entry`（`:67-100`）：将非成员 `carol`（`is_admin=True`）调用 `POST /api/v1/entries/team-share/shares` 的期望状态码从 `201` 更新为 **`404`**。
   - **修改理由**：依据 `P2-design.md` §1.3 R4 / §2 Q16 与 BDD-32 裁决，`admin` 不再短路 team 成员 L4 规则（`admin_domain` 要求 `resource.team_id is None`），非成员 admin 对他人 team entry 无 share 权限；`test_team_visibility.py` 经核查无此类 admin 绕过断言，无需改动。

## 3. 自检实测结果
- `cd /home/kity/oclab/peekview/backend && timeout 300s .venv/bin/python -m pytest tests/test_entry_lifecycle.py tests/test_share_team.py tests/test_team_visibility.py tests/test_archived_visibility.py tests/test_star_visibility.py tests/test_team_validation.py -q`：**72 passed（exit 0）**。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_fitness.py -k "not frontend_routes" --tb=short -q`：**5 passed（exit 0）**（`test_bdd_3_l4_decide_unique_and_scattered_checks_removed` 等全绿）。
- `cd /home/kity/oclab/peekview/backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_access_decision.py -k "test_z2_ or test_bdd_32 or test_bdd_2 or test_bdd_39 or test_c4_c5" --tb=short -q`：**5 failed（exit 1）**——均阻塞于下游批次尚未落地：
  - `test_z2_z4` / `test_bdd_32` / `test_bdd_39`：`sqlite3.OperationalError: no such table: oauth_clients`（`b9`/`b10` 建表/配置问题：`oauth_clients` 仅在 `oauth.enabled=True` 迁移/装配时需建表或 `b9` 已建但需核查为什么 `oauth_clients` 缺失——见 `P4-progress-b6.md` 同现象）。
  - `test_bdd_2`：`cfg_idx=1`（设 `server.api_key` 时 `POST /api/v1/teams` 带 JWT 被 `main.py` `b10` 中间件拦截）。
  - `test_c4_c5`：`reserved slug 'settings' must be rejected, got 201`（`b10` 才将 `"settings"` 加入 `main.py:FRONTEND_ROUTES`）。
  - **独立隔离实测补充**（剔除上述 `b9`/`b10` 依赖后，直接对 `b4` 实现跑原用例逻辑）：
    - `test_z3_n10_r11_five_resource_kinds_and_share_admin_team`：**1 passed（exit 0）**（R11 admin + `?share=` 非成员 team entry → 404 通过）。
    - `C4_C5_DYNAMIC_SLUG_GUARD_PASSED`：`"explore"` / `"login"` / `"api"` / `"users"` / `"health"` + `monkeypatch` `FRONTEND_ROUTES` 均返 400，随机 slug 返 201。
    - `BDD2_48_CELLS_PASSED`（`server.api_key=""`）：48 格全通过，`allow_local` delete 保留 200。
    - `Z2_Z4_CONTAINER_BRANCHES_PASSED`：`allow_anonymous_create=False` → 401；`Container` L4 四分支（非成员 422 / 非成员 admin 422 / 未知 team 422 / 个人 201 / 匿名带 team 422 / 匿名强制公开 201）全通过。
- **跨文件既有用例兼容性发现（供主 Agent / P5 关注，未越界修改）**：
  - 跑 `tests/test_entry_service.py` 与 `tests/test_fts_content.py` 时，`TestUpdateEntry`（3 条：`test_entry_service.py:255-296`）与 `TestBDD4FTSSyncAfterFileChanges`（3 条：`test_fts_content.py:266,280,308`）共 6 条旧单元测试直接调用 `entry_service.update_entry(slug, ...)` 更新无主（`owner_id=None`）entry 且未传 `current_user_id` 或 `is_api_key_auth=True`。旧代码因 `None != None` 为 False 误放行；收敛到 `decide()` 后，`owner` 谓词按 SPEC 要求 `authority.user_id is not None`，故返回 `NotFoundError`。因 `test_entry_service.py` 与 `test_fts_content.py` 不在 `b4` 授权修改范围内，未改动该 2 个测试文件。
- `cd /home/kity/oclab/peekview && timeout 180s make lint`：**`All checks passed!`（exit 0）**。
