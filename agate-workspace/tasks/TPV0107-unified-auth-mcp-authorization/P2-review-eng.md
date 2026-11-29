---
phase: P2
task_id: TPV0107
type: review
parent: P2-design.md
trace_id: TPV0107-P2-review-eng-r5-20261129
status: approved
created: '2026-11-29'
agent: plan-eng-review
reviewed_md5: 0fbef1cbf7918508518cc4d1fcbfdd84
---

# P2-review-eng（终审轮 r5）—— 工程经理评审（TPV0107）

## 0. 评审对象指纹

| 项 | 值 |
|---|---|
| 文件 | `P2-design.md` |
| md5 | **`0fbef1cbf7918508518cc4d1fcbfdd84`** |
| 行数 / 字节 | **2026 行 / 227160 B** |
| 上游 | `P1-requirements.md`（未改动） |
| 复审基准 | r4 `P2-review-eng.md`（rejected，Z4 阻塞；Z1–Z3 / N10 / N6b 已闭合） |
| UI 节核对 | `## UI 设计` 节与 r3 版（`P2-design.before-r4.md`）逐字节相等，零变动 |

`[PROD_NOT_TOUCHED]` 本轮全部校验均在隔离环境（`PEEKVIEW_DEBUG_MODE=1` + `TemporaryDirectory`）运行，未触碰 `:8080` 生产服务、`~/.peekview/` 或 pipx 安装。

---

## 1. 结论

**status: approved** —— 上轮唯一阻塞项 **Z4** 与此前 **Z1 / Z2 / Z3 / N10 / N6b** 已全部真修好；`.agate-tmp/p2-arch-r3/verify_spec_derived.py` 经逐行审计无作弊、复跑 **12/12 checks PASS**（含 `CHECK-10` 58 端点总账对账与 `CHECK-11` `Container` 6 场景求值），`P2-design.md` 已具备 P3 红灯与 P4 实现的锁定就绪度。

### 1.1 历史问题闭合总表（Z1–Z4 + N10 / N6b）

| 问题 | 本轮状态 | 核实依据 |
|---|---|---|
| **Z1**（`DELETE /api/v1/apikeys/{id}` 误赋 `scope: delete` + 16 禁授端点缺 OAuth 拒止） | **已修好** | `<AUTHZ-SPEC>:749` 为 `scope: forbidden, tier: delete, resource: ApiKey`（`forbidden` 未入 `:630-637` `action_to_scope` / `scope_set`，保持 D4 的 4 类与 I-B）；`:763-778` 列 15 个 `forbidden_for_oauth`、`:796-799` 列 3 个 `admin/oauth/clients*`。`security/credential_limit.py`（`:80, :830-835`）导出 `require_non_oauth_auth` 与 `ensure_first_party_credential`，覆盖 `api/apikeys.py`（`b6`，3 文件）、`api/auth.py`（`b10`，2 文件）及 `auth.py::require_admin`（`:67`，零 `oauth` 字样）。`§6 #20:1457` 已落可执行红灯。 |
| **Z2**（`decide()` 只返 bool 与 `Container` 401/403/422 冲突） | **已修好** | 全文无「只返 bool」残留矛盾；`:82, :703-715, :963-966, :974-982` 统一 `decide() -> Decision(allow, failed_layer, reason)` 与 `layer_status`（`L3→401`、`L2→403`、`L4→deny_status[kind]`）；`public_container`（`:650`）含 `and container.team_id is None`。 |
| **Z3**（虚构 `/api/v1/files/{id}/content` + 漏 `api/files.py` 3 路由） | **已修好** | 虚构路径已删，`:732-734` 替换为 `api/files.py:186/227/305` 的 3 条真实路由；参数名 `{user_id}` / `{key_id}` 与 `openapi()` 一致。 |
| **Z4**（`<AUTHZ-SPEC>:648` `self_owned` 漏 `resource.team_id is None` + 未知 `team_id` 折叠风险） | **已修好** | `<AUTHZ-SPEC>:648` 已补为 `authority.user_id is not None and resource.owner_id == authority.user_id and resource.team_id is None`；`§2.16.6:1001-1006` 明确仅当未传或空串时 `team_id=None`，非空未知 `team_id` slug 绝不折叠为 `None`（直接 `ParameterValidationError` 422 或非 `None` 未解析哨兵致四谓词全 False 返 422）；`§6 #20:1458` 已落 `Container` 四分支、`§2.16.10:1180,1186` 与 `§6 #19:1452-1455` 同步 `CHECK-11`；`verify_spec_derived.py:209-212, 504-549` 新增 `CHECK-11`（6/6 场景全 PASS）。 |
| **N10**（`predicate_defs.team_member` 与 `Team` 无 `team_id` 冲突） | **已闭合** | `<AUTHZ-SPEC>:643` 改为 `(resource.key if resource.kind == 'Team' else resource.team_id)`，`§2.16.5:934`、`verify_spec_derived.py:214` 与 `§6 #20:1459` 已同步。 |
| **N6b**（`§6 #11` grep 断言串未匹配签名行） | **已闭合** | `§6 #11:1425` 为 `grep -c "^UserPermission(credential, scope_action) ->" P2-design.md` == 1，实测返回 **1**（仅命中 `:811`）。 |

### 1.2 `CHECK-10`、`CHECK-11` 与 `app.openapi()` 58 端点核查结论

1. **`CHECK-10`（`.agate-tmp/p2-arch-r3/verify_spec_derived.py:443-502`）**：在 `TemporaryDirectory` 中调用 `create_app().openapi()` 收集 58 条 HTTP 操作，校验 `endpoints`（27）+ `account`（2）+ `forbidden_for_oauth`（15）+ `public_or_redirect`（14）四桶两两不相交、与 `openapi_ops` 双向差集为空（0 幻觉、0 遗漏），校验 `DELETE /api/v1/apikeys/{key_id}` 的 `scope == "forbidden"` 且 `"forbidden" not in scope_set`，校验 `oauth_added_forbidden_for_oauth` 3 项不计入 58；`14 public_or_redirect` 与 `2 account` 对照路由源码均无遗漏受保护端点。
1. **`CHECK-11`（`.agate-tmp/p2-arch-r3/verify_spec_derived.py:209-212, 504-549`）**：断言 `<AUTHZ-SPEC>.predicate_defs.self_owned` 含 `resource.team_id is None`、`public_container` 含 `container.team_id is None`，并直接用 `<AUTHZ-SPEC>` 对 `Container` 6 个场景求值（非成员普通用户/admin 传 `team_id=7` → False、未知 `team_id` 非 None 哨兵 → False、个人 `team_id=None` → True、匿名传 `team_id=7` → False、team 成员 `team_id=7` → True），全部 PASS；`verify_spec_derived.py` 总计 **12/12 checks PASS**。

---

## 2. 架构问题（阻塞级）

无。

---

## 3. 架构问题（非阻塞）

无（历史 N1–N10 已全部闭合）。

---

## 4. 测试缺口（P3 需按 `§6` 落地）

无遗留未登记缺口——Z1–Z4、N10 与既有 X1–X4 的红灯基线均已锁定在 `P2-design.md` `§6`（第 1–20 条）及 `verify_spec_derived.py`（`CHECK-1..11`）。

---

## 5. 锁定决策

1. **`<AUTHZ-SPEC>` 单一来源 + `verify_spec_derived.py`（`CHECK-1..11`）派生校验机制**：`USER_ACTIONS` / `ANONYMOUS_ACTIONS` 由 `action_to_scope` 派生（I-A/I-B/I-C），48 格 P1 表四与 58 条 OpenAPI 操作零差异。
1. **三层合取 + 分层状态码**：`decide() -> Decision(allow, failed_layer, reason)`，`L3→401`、`L2→403`、`L4→deny_status[kind]`（`Entry`/`Team`/`EntryReadStats` 404、`ApiKey` 403、`Container` 422）。
1. **Z1 禁授阻断**：`DELETE /api/v1/apikeys/{key_id}` 标记 `scope: forbidden`（不入 `scope_set`）；16+3 禁授端点经 `require_non_oauth_auth` 与 `require_admin` 内置 `ensure_first_party_credential`（`security/credential_limit.py`）阻断 `OAUTH_ACCESS_TOKEN` 返 403，`auth.py` 保持零 `oauth` 字样。
1. **Z4 `Container` 隔离约束**：`self_owned` 限定 `resource.team_id is None`，`public_container` 限定 `container.team_id is None`，非空未知 `team_id` slug 绝不折叠为 `None`；`Team` 与 `Container` 不含 `admin_domain`，R11（`?share=` 对 admin + 非成员 team entry → 404）接受并入 P3 红灯。
1. **既有架构基线**：`archived` / `expires_at`（无 `expired` 状态）、`team_owner` 独立谓词（read/download 档）、B1 `scopes` 归一（`ApiKey.scopes=NULL` 全权）、`allow_local` 保留现状不收敛、`[SCOPE+]` §7.4 C1–C5、`dispatch_plan` 15 批（每批 `output` ≤ 3）及 `## UI 设计`（与 `plan-design-review` r2 一致）全部锁定。

---

*评审依据：`P2-design.md`（md5 `0fbef1cbf7918508518cc4d1fcbfdd84` / 2026 行 / 227160 B）+ `P2-design.before-r4.md` UI 节一致性比对（`True`）+ 源码直读（`api/auth.py`、`api/apikeys.py`、`api/admin.py`、`api/files.py`、`api/teams.py`、`api/config_router.py`、`api/captcha_router.py`、`services/entry_service.py`、`auth.py`、`main.py`、`tests/test_apikey.py`、`tests/test_team_validation.py`）+ `app.openapi()` 58 项操作实测 + `.agate-tmp/p2-arch-r3/verify_spec_derived.py` 逐行审计与复跑（12/12 PASS）。*
*`[PROD_NOT_TOUCHED]`*
