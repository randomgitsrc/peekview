---
phase: P2
task_id: TPV0107
type: progress
parent: P2-design.md
trace_id: TPV0107-P2-progress-eng-r4-20261129
status: draft
created: '2026-11-29'
agent: plan-eng-review
reviewed_md5: 497a13372e84bff08ee04624f02e434b
---

# P2-progress-eng-r4 — plan-eng-review 复审（TPV0107 第 4 轮）

`[PROD_NOT_TOUCHED]` 本轮全部读取与只读校验均在隔离参数（`PEEKVIEW_DEBUG_MODE=1` + `TemporaryDirectory`）下执行，未触碰 `:8080` 生产服务、`~/.peekview/` 或 pipx 安装，未执行任何 git 写操作，未修改 `P2-design.md` / `P1-requirements.md`。

## 0. 评审对象指纹

| 项 | 启动时实测 | 结束时实测 |
|---|---|---|
| `P2-design.md` md5 | `497a13372e84bff08ee04624f02e434b` | `497a13372e84bff08ee04624f02e434b` |
| 行数 / 字节 | 2023 行 / 225872 B | 2023 行 / 225872 B |
| `## UI 设计` 节 | 与 `.agate-tmp/p2-arch-r4/P2-design.before-r4.md` 逐字节一致（`True`） | 一致 |

## 1. 读入与基线核验

1. 读取 `~/.agate/v0.83.4/agate/assets/review-roles/plan-eng-review.md`、`P2-dispatch-context-plan-eng-review-r4.md`、`AGENTS.md`、`agate-workspace/agents/project.md`、上轮 `P2-review-eng.md`（r3，rejected）。
1. 通读 `P2-design.md` frontmatter / `dispatch_plan`（`:1-33`）、`§1` 影响面（`:56-240`）、`§2 Q13`（`:535-568`）、`§2.16` `<AUTHZ-SPEC>` 与各小节（`:615-1325`）、`§4 files_to_read`（`:1339-1379`）、`§6` 完成标志（`:1411-1462`）、`§8 dispatch_plan`（`:1889-1966`）。

## 2. Z1–Z3 + N10 + N6b 逐条核查

1. **Z1（已真修好）**：
   - `<AUTHZ-SPEC>:749` 将 `DELETE /api/v1/apikeys/{key_id}` 改为 `scope: forbidden, tier: delete, resource: ApiKey`；`:629, :637` 明确 `forbidden` 不入 `action_to_scope` 与 `scope_set`（保持 4 类与 I-B）。
   - `<AUTHZ-SPEC>:763-778` 列出其余 15 个 `forbidden_for_oauth` 端点，`:796-799` 列出新增 3 个 `admin/oauth/clients*` 端点；`§1.1:67/80/90/91` 与 `§2.16.2:830-835` 明确 `security/credential_limit.py` 导出 `require_non_oauth_auth` 与 `ensure_first_party_credential`，阻断 `OAUTH_ACCESS_TOKEN` 返 403 并保留 `SESSION_JWT` / `API_KEY` 走 `decide()`，且 `auth.py` 不引入 `oauth` 字样。
   - `dispatch_plan` 的 `b6`（含 `api/apikeys.py`，3 文件）与 `b10`（含 `api/auth.py`，2 文件）均满足单批 ≤ 3 文件；`§6 #20:1454` 覆盖全部 4 类禁授端点与 `DELETE /apikeys/{key_id}` 回归断言。
1. **Z2（主体已修好，但在复核 `Container` L4 时发现新阻塞 Z4）**：
   - `grep` 确认全文无残留「只返 bool」矛盾（仅 `:1241` 为 r2→r3 历史修订表记录）；`:82, :703-715, :963-966, :974-982` 已统一 `decide() -> Decision(allow, failed_layer, reason)` 与 `layer_status`（`L3→401`、`L2→403`、`L4→deny_status[kind]`）。
   - `<AUTHZ-SPEC>:650` `public_container` 已补 `and container.team_id is None`。
   - **新阻塞 Z4**：逐条核对 `<AUTHZ-SPEC>:648`（`self_owned`）与 `§2.16.6:1001-1003`（`Container` 构造）及 `tests/test_team_validation.py:71-116` 时发现，`<AUTHZ-SPEC>:648` 定义 `self_owned: "authority.user_id is not None and resource.owner_id == authority.user_id"` **缺少 `and resource.team_id is None`**。由于 `Container(owner_id=credential.user.id, team_id=team.id)` 把已认证请求者的 `user.id` 赋给 `owner_id`，任何已登录非成员（含非成员 admin）传他人 `team_id` 调 `POST /api/v1/entries` 都会使 `self_owned == True`、L4 放行（201），直接打红 `tests/test_team_validation.py:83-99`（要求 422）并违背 `§2.16.6:1033` 与 `§6 #20:1455`；同时 `:1002` 未写明未知 `team_id` slug 不得回退成 `team_id=None`。
1. **Z3（已真修好）**：
   - 虚构 `/api/v1/files/{id}/content` 已删除，`:732-734` 替换为 `api/files.py:186/227/305` 真实 3 路由，参数名 `{user_id}` / `{key_id}` 与 `openapi()` 一致。
1. **N10（已闭合）**：
   - `<AUTHZ-SPEC>:643` 与 `§2.16.5:934` 明确 `predicate_defs.team_member` 对 `Team` 取 `resource.key`；`verify_spec_derived.py:212` 与 `§6 #20:1456` 同步落地。
1. **N6b（已闭合）**：
   - `§6 #11:1425` 改为 `grep -c "^UserPermission(credential, scope_action) ->" P2-design.md` == 1，实测返回 `1`（仅命中 `:811`）。

## 3. CHECK-10 源码审计与 `app.openapi()` 58 端点对账

1. 逐行审查 `.agate-tmp/p2-arch-r3/verify_spec_derived.py:443-500`（`CHECK-10`）：确认其直接在隔离 `TemporaryDirectory` 中调用 `create_app().openapi()` 提取全量 58 条 HTTP 操作，校验 `endpoints`（27）+ `account`（2）+ `forbidden_for_oauth`（15）+ `public_or_redirect`（14）四桶两两不相交、与 `openapi_ops` 双向差集为空（0 幻觉、0 遗漏），校验 `DELETE /api/v1/apikeys/{key_id}` 的 `scope == "forbidden"` 且 `"forbidden" not in scope_set`，校验 `oauth_added_forbidden_for_oauth` 3 项不计入 58。无硬编码豁免或作弊；复跑结果 11/11 PASS。
1. 对照 `backend/peekview/api/{auth,captcha_router,config_router,files,admin,apikeys}.py` 与 `main.py` 逐条核查 `14 public_or_redirect` 与 `2 account` 端点：
   - `2 account`（`POST /api/v1/auth/logout`、`GET /api/v1/auth/me`）无资源范围要求，排除合理。
   - `14 public_or_redirect`（`/`、`/auth/{login,register}`、`/captcha/{challenge,redeem,siteverify}`、`/config/{captcha,diagram,limits}`、`/health`、`/llms.txt`、`/metrics`、`/{slug}/raw`、`/{path}`）均属公开/登录注册/静态或重定向端点（其中 `/{slug}/raw` 重定向到已收敛的 `/api/v1/entries/{slug}/raw`，`/{path}` JSON 分支复用已收敛的 `resolve_entry_raw`），无遗漏权限保护端点。

## 4. 产出与自检

1. 覆盖写入 `P2-review-eng.md`（`status: rejected`、`agent: plan-eng-review`、`reviewed_md5: 497a13372e84bff08ee04624f02e434b`），检查 `check-frontmatter.py` exit 0，确认无行首 `- PASS` / `- FAIL`。
