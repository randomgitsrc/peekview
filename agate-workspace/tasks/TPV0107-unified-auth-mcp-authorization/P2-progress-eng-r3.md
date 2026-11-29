---
phase: P2
task_id: TPV0107
type: progress
parent: P2-design.md
trace_id: TPV0107-P2-progress-eng-r3-20261129
status: draft
created: '2026-11-29'
agent: plan-eng-review
reviewed_md5: 24d62c969e23f9a713aacf75c6ad9b46
---

# P2-progress-eng-r3 — plan-eng-review 复审（TPV0107 第 3 轮）

`[PROD_NOT_TOUCHED]` 本轮全部工作目录限制在 `/home/kity/oclab/peekview/.agate-tmp/p2-eng-r3/`，未触碰 `:8080` 生产服务、`~/.peekview/` 或 pipx 安装。

## 0. 评审对象指纹

| 项 | 启动时实测 | 结束时实测 |
|---|---|---|
| `P2-design.md` md5 | `24d62c969e23f9a713aacf75c6ad9b46` | `24d62c969e23f9a713aacf75c6ad9b46` |
| 行数 / 字节 | 1947 行 / 215896 B | 1947 行 / 215896 B |

## 1. 读入与基线核验

1. 读取 `~/.agate/v0.83.4/agate/assets/review-roles/plan-eng-review.md`、`P2-dispatch-context-plan-eng-review-r3.md`、`agate-workspace/agents/project.md`、`AGENTS.md`、上轮 `P2-review-eng.md`（rejected）。
1. 读取 `P2-design.md` 的 `<AUTHZ-SPEC>`（`:615-746`）、L2/L3/L4 形式化与 §2.16.3 三张档位表（`:748-842`）、§2.16.4–2.16.10（`:844-1195`）、§7 变更登记（`:1387-1542`）、§8 15 批 `dispatch_plan`（`:1813-1890`）及全文关联节。
1. 复跑 `check-frontmatter.py P2-design.md`（exit 0）与 `check-gate.py P1`（exit 2，P1 未变）。

## 2. `verify_spec_derived.py` 逐行源码审查与复跑

1. 逐行阅读 `.agate-tmp/p2-arch-r3/verify_spec_derived.py`（452 行）：
   - `extract_spec()` 从 `P2-design.md` 解析 `<AUTHZ-SPEC>` YAML。
   - `parse_md_tables()` 从 `P2-design.md` §2.16.3 解析三张 Markdown 档位表。
   - `parse_p1_table4()` 从 `P1-requirements.md` 解析 12 行 × 4 列 = 48 格状态码矩阵。
   - `decide()` 与 `CHECK-3` 直接消费 `spec["actions"]`、`spec["action_to_scope"]`、`spec["kind_tier"]`、`spec["status_tier"]`，无 `USER_ACTIONS` / `ANONYMOUS_ACTIONS` / `action_to_scope` / 档位表的硬编码副本（仅 `predicate_holds` 实现 10 个谓词的求值 DSL，`CHECK-5`/`CHECK-8` 断言 `deny_status` 与无越权回归不变量）。
1. 复跑 `backend/.venv/bin/python .agate-tmp/p2-arch-r3/verify_spec_derived.py` → exit 0，10/10 checks 通过（48 格差异 0 格）。

## 3. 第一优先：X1–X4 源码对照核实

1. **X1**：`<AUTHZ-SPEC>:620-634` 与 `:766-769` 已由 `action_to_scope` / `actions.user` 派生，含 `download -> read` 与 `anonymous_base: [read, download]`，`I-A/I-B/I-C` 锁死；48 格全量一致。**已修**。
1. **X2**：核实 `backend/peekview/models.py:31-36`（`EntryStatus` 仅 `active` / `archived` / `published`，无 `expired`）；核实 `backend/peekview/services/entry_service.py:419-431`（archived 读三分支）与 `:812-814`、`1010-1018`、`share_service.py:57-58`。复跑 `verify_archived_live.py`（28/28 格一致）及 4 个回归测试文件（60 passed）。**已修**。
1. **X3**：核实 `backend/peekview/api/teams.py:45-101` 与 `team_service.py:82-220`（Team 确无 admin 旁路，`get_team` 不传 `is_admin`，`_assert_owner` 返 404，`leave_team` 对 owner 返 400 / 非成员 404）；核实 `apikey_service.py:130-148`（admin 可撤、非 owner 非 admin 403）；核实 `api/entries.py:379-399`（reads 对 admin=200、非 owner 非 admin 404）。主体已修，但发现两项与 `<AUTHZ-SPEC>` / `deny_status` 的实质冲突（记为 **Z1**、**Z2**）。
1. **X4**：核实 `resource is None`（4 个列表/批量端点）与 `Container`（2 个新建端点）分流，但对照 `app.openapi()` 58 项操作时发现 `<AUTHZ-SPEC>.endpoints` 含不存在路径且漏 3 个真实文件端点（记为 **Z3**）。

## 4. 第二优先：r3 新增内容与 N5–N9 逐条核查

1. **`team_owner` 谓词**：核实 `entry_service.py:90-101`、`437-443`、`806-814`、`1010-1018` 与 `share_service.py:51/129/169`，确认现有代码在 read/download 档允许 `is_team_owner`，而在 write/delete/share 档**均只允许 `entry.owner_id` 或 `is_admin`**（不含 `team_owner`）。设计只在 read/download 档加 `team_owner` 与源码完全一致。另发现 `predicate_defs.team_member`（`:640`）要求 `resource.team_id is not None` 与 §2.16.5 `:873`「`Team` 无 `team_id` 字段」存在口径矛盾（记为 **Z3b**）。
1. **`Container.public_container` 与匿名建 entry**：核实 `api/entries.py:112-114`（`allow_anonymous_create=False` 抛 `AuthenticationError` 401）、`:137-139`、`entry_service.py:265-267`（匿名强制 `is_public=True`）、`entry_service.py:1277-1293`（`_resolve_team_for_user` 抛 `ParameterValidationError` 422），并核实 `tests/test_apikey.py:350-358` 断言 `allow_anonymous_create=False` 必须返回 **401**、`tests/test_team_validation.py:71-116` 断言无效/非成员/匿名 `team_id` 返回 **422**。由此确认 `P2-design.md:902-903`「`decide()` 只返 `bool`，全按 `deny_status[Container]=422` 返回」会破坏 `test_apikey.py:356` 与 BDD-23（记为 **Z2**）。
1. **R11（`?share=` 对 admin 由 200 → 404）**：核实 `api/entries.py:47/264/296`、`api/files.py:506/525` 与 `tests/test_share_access.py:296`、`tests/test_team_visibility.py:124-152`，确认 R11 成因准确、不会打红既有测试。
1. **其余 33 端点排除核查**：用隔离 `create_app().openapi()` 实测全部 **58** 项操作，逐项核对 `<AUTHZ-SPEC>.endpoints`（25 项）与 Q13（58 项），发现：
   - **Z1（严重阻塞）**：`<AUTHZ-SPEC>:738` 给 `DELETE /api/v1/apikeys/{id}` 赋了 `scope: delete`，直接违反 Q13 `:546/:548`（「`apikeys/*` 4 项属不可授予·禁止，OAuth Grant 永远不得覆盖」），且使持 `delete` scope 的 OAuth token 能撤销用户 API Key；此外其余 15 个 `不可授予·禁止` 端点（`admin/*` 9+3、`POST/GET/DELETE /apikeys*`、`change-password`、`PATCH/DELETE /auth/me`）仅用 `require_auth`/`require_admin`（经 `get_current_user` 解析 `OAUTH_ACCESS_TOKEN`），设计未给出阻止 `OAUTH_ACCESS_TOKEN` 访问这 16 个端点的规则（持 `read` OAuth token 可直接 `POST /api/v1/apikeys` 签发全权 `pv_` key，构成 I1 提权漏洞）。
   - **Z3（阻塞）**：`<AUTHZ-SPEC>:723` 写了全仓不存在的 `GET /api/v1/files/{id}/content`，而 `api/files.py` 实际注册的 3 个端点（`GET /api/v1/entries/{slug}/files/{file_id}`、`/content`、`/render`）未入表。
   - 其余 14 个匿名/公开路由与 2 个 `account` 路由排除合理。
1. **N5–N9 闭合**：N5、N5b、N7、N8、N9 均已闭合；N6（`§6:1353`）因 `:756` 参数改名为 `scope_action`，`grep -c "UserPermission(credential, action) ->"` 仍只命中断言自身行（记为非阻塞 **N6b**）。

## 5. 第三优先：回归与格式自检

1. 脚本验证 `dispatch_plan`（15 批、`parallel_limit=15`、15 批 `output` 均 ≤ 3、13 个既有 `tests_filter` 文件均存在且 8 个 `test_tpv0107_*.py` 属 P3 待建）。
1. 覆盖写入 `P2-review-eng.md`（`status: rejected`、`agent: plan-eng-review`、`reviewed_md5: 24d62c969e23f9a713aacf75c6ad9b46`），用 `agate-md-field-set.py` 写入 frontmatter 并运行 `check-frontmatter.py` 确认 exit 0。
