---
phase: P7
task_id: TPV0107
type: consistency
parent: P2-design.md
trace_id: TPV0107-P7-20261130
status: done
created: '2026-11-30'
agent: consistency-reviewer
prod_touched: false
# ── v2.0 机器计数 ──
blocker_count: 0
deviation_count: 6
deviation_critical_count: 0
design_gap_count: 9
design_gap_reviewed_count: 9
code_map_new_files_count: 0
code_map_reviewed_count: 0
# ── 成对声明（批 E 跨文件聚合面）──
design_gaps:
- id: DG1
  text: >-
    P4-implementation.md:203 —— `main.py` 全局 master key 中间件原写
    `len(token.split(".")) != 3 and token == api_key` 是恒假死代码（注释称「3 段 JWT 就跳过」，
    条件却要求「不是 3 段」），使「已设 master key 时携带合法会话 JWT 的一切请求被 401」；
    实现改为 `== 3 or token == api_key`，非 JWT 形态 master key 行为不变。
- id: DG2
  text: >-
    P4-implementation.md:209 —— `init_db(oauth_enabled=)` 在 `create_app` 与 `lifespan`
    两处都传；派发指引只点名前者，但 `lifespan` 是真实启动路径的同名调用，只改一处会使
    测试路径与生产启动路径行为分裂。
- id: DG3
  text: >-
    P4-implementation.md:214 —— `.well-known` 的干净 404 落在 `serve_spa_catchall` 内而非
    独立路由；P2 §4 只要求「未知子路径不产生 Entry not found」，放在 catch-all 内可覆盖任意
    未知子路径且不新增路由条目、不影响 BDD-19 的 index 断言。
- id: DG4
  text: >-
    P4-implementation.md:222 —— P2 未规定 consent 端点的请求体编码，实现同时接受
    `application/json` 与 form-encoded（单测用 JSON、E2E 用表单），未引入 Content-Type
    分支上的行为差异。
- id: DG5
  text: >-
    P4-implementation.md:227 —— P2 未规定 consent-context 的非法 client / 越权 scope 的
    具体状态码，实现取 `400`（对齐前端 spec 的 `error.code` 契约 `invalid_client` /
    `scope_forbidden`），未使用 `404`。
- id: DG6
  text: >-
    P4-implementation.md:233 —— `mount_oauth` 用 `add_api_route` 逐条扁平注册
    `.well-known` 路由而非 `include_router`：FastAPI 0.138.0 的 `include_router` 把路由包进
    `_IncludedRouter` 嵌套节点，导致 BDD-19 的扁平 `app.routes` 路径断言看不到 `/.well-known/*`。
- id: DG7
  text: >-
    P4-implementation.md:239 —— P2 未规定 `POST /api/v1/admin/oauth/clients` 的失败状态码，
    实现取 `400`（`ValidationError`），落在 BDD-44 断言允许的 `{400,403,422}` 内。
- id: DG8
  text: >-
    P4-implementation.md:245 —— P2 未指定 `activeTab` 在 `route.query` 不响应式更新时的行为；
    实现把 `activeTab` 由纯 computed 改为 `tabOverride` ref + `watch(route.query.tab)` 重置的
    双向 computed，以确保 tab 点击后内容区立即切换。
- id: DG9
  text: >-
    P4-implementation.md:289-372 §5.4 的 `b4` 记录 —— 汇总期发现 `api/teams.py` 未把
    `request.state.credential` 传进 `team_service`，导致 `decide()` 恒判
    `_fallback_credential` 伪造的 SESSION_JWT 全权凭证，L2 被完全旁路（`teams`/`shares`/`stars`
    共 13 条路由）。P4 原文明确声明「这不是 [DESIGN_GAP]」，单列成节供主 Agent 裁决；
    该缺口已在同一 P4 期间由 `p4-l2fix` 修复（本 P7 实测复核，见 §1.9）。
design_gap_reviews:
- gap: DG1
  verdict: accepted
  checked_against:
  - P4-implementation.md:203-207
  - 源码 backend/peekview/main.py:380
  - 测试 backend/tests/test_tpv0107_access_decision.py:786-795
  - orchestrator-log.md:218
  basis: in_bdd
  note: 既有缺陷修复，落 BDD-38 兼容面；实测 main.py:380 为 `== 3 or token == api_key`。
- gap: DG2
  verdict: accepted
  checked_against:
  - P4-implementation.md:209-212
  - 源码 backend/peekview/main.py:94（lifespan）与 :206（create_app）
  - P4-progress-b10.md:44
  basis: in_bdd
  note: 两处均传 oauth_enabled，测试路径与 uvicorn 启动路径一致。
- gap: DG3
  verdict: accepted
  checked_against:
  - P4-implementation.md:214-219
  - 源码 backend/peekview/main.py:650
  - P1-requirements.md:459（BDD-19）
  basis: in_bdd
  note: main.py:650 `if path == ".well-known" or path.startswith(".well-known/")` 实测在位。
- gap: DG4
  verdict: accepted
  checked_against:
  - P4-implementation.md:222-226
  - 源码 backend/peekview/oauth/server.py:89-102
  - backend/tests/test_tpv0107_csrf.py:136（JSON 消费方）
  - P1-requirements.md:612（BDD-42）
  basis: in_bdd
  note: >-
    实现接受两种编码 = JSON 的超集，无行为分叉。但 P4 陈述的「E2E 用表单」这一消费方在
    当前仓库不可证（见 §8 的 F4）：E2E 的 consent 走真实页面按钮，`form:` 只用于
    `/oauth/token`（spec:188）。裁定不变（超集无害），仅依据陈述需修正。
- gap: DG5
  verdict: accepted
  checked_against:
  - P4-implementation.md:227-231
  - 源码 backend/peekview/oauth/server.py:135,145,149
  - 源码 backend/peekview/exceptions.py:34-42（ValidationError.status_code = 400）
  - P1-requirements.md:612（BDD-42）
  basis: in_bdd
  note: 400 + `error.code` 可区分（`invalid_client` vs `scope_forbidden`），未放宽枚举面（两者均需已认证）。
- gap: DG6
  verdict: accepted
  checked_against:
  - P4-implementation.md:233-237
  - 源码 backend/peekview/oauth/server.py:418-442
  - P1-requirements.md:459（BDD-19 扁平 app.routes 断言）
  basis: in_bdd
  note: server.py:430 `add_api_route` 用于 `.well-known`，:442 `include_router` 用于业务路由，双轨并存。
- gap: DG7
  verdict: accepted
  checked_against:
  - P4-implementation.md:239-242
  - 源码 backend/peekview/oauth/server.py:343-411（3×Depends(require_admin)）
  - backend/tests/test_tpv0107_oauth_lifecycle.py:393（断言 {400,403,422}）
  - P1-requirements.md:626（BDD-44）
  basis: in_bdd
  note: 400 落在 BDD-44 允许集内，与项目既有 InvalidSlugError(400) 风格一致。
- gap: DG8
  verdict: accepted
  checked_against:
  - P4-implementation.md:245-249
  - 源码 frontend-v3/src/views/SettingsView.vue:97-108
  - 回归实测 vitest t068/t080/AuthorizedAppsTab/ConfirmDialog.escape 共 36 passed / 3 skipped
  - P1-requirements.md:607（BDD-41）
  basis: in_bdd
  note: SettingsView.vue:97 `tabOverride` + :99 `watch(() => route.query.tab, …)` + :103 双向 computed 实测在位。
- gap: DG9
  verdict: accepted
  checked_against:
  - P4-implementation.md:289-372（§5.4 全文）
  - 现状源码 backend/peekview/api/teams.py:12,38-134（9 处 credential）
  - 现状源码 backend/peekview/api/shares.py:7,35,51,69（4 处）、api/stars.py:7,30,45（3 处）
  - 现状源码 backend/peekview/services/star_service.py:227-238,296
  - P4-progress-l2fix.md:1-72
  - 测试 backend/tests/test_tpv0107_l2_bypass.py（4 用例，实跑 5 passed）
  - orchestrator-log.md:226-229
  basis: in_bdd
  note: >-
    该记录已过期为「已修复」：`p4-l2fix` 把 `_user_or_master_credential` 提到
    `api/_shared.py`，13 条路由透传真实 credential；`star_service` 新增 credential 形参与
    `decide()` 接入。本 P7 实测 `pytest test_tpv0107_l2_bypass.py` 全绿。
    但 P4 原文 §5.4 未就地标注「已修复/已过期」（见 §8 的 F1），属文档时效缺口而非实现缺口。
scope_plus: []
scope_resolved: []
findings:
- id: F1
  severity: warning
  text: >-
    P4-implementation.md §5.4（:289-372）与 §2 第 5/6 行（:48-49）仍以「现时缺陷」语气描述
    teams/shares/stars 未透传 Credential，但该缺口已在同一 P4 commit（a4e02aa8）内由
    `p4-l2fix` 修复。§5.4 节内无任何「已过期 / 已修复 / CORRECTION」标注（实测
    `awk 'NR>=289&&NR<=372' P4-implementation.md | grep -E '已修复|已过期|l2fix|CORRECTION'`
    零命中）。后续读者会把它当现时风险，P8 发布说明也可能误抄。
  status: open
- id: F2
  severity: warning
  text: >-
    P4-implementation.md:387（§6 #12c 备注）与 :400（小计）仍称 `GET /stars`、`GET /teams`
    的 `decide()` 实际收到 `_fallback_credential` 伪造的全权凭证；现状为
    `star_service.py:296 raise_for_decision(decide(cred, "read", None))` 且 `cred` 来自
    路由透传的真实 credential（`api/stars.py:30,45`），`team_service.py:161` 同理。
  status: open
- id: F3
  severity: warning
  text: >-
    P4-implementation.md:477（§10 三行摘要第 2 条）仍写「`b14` … `oauth-deployment.md` 与
    `seed-debug.py` 的 OAuth 段缺失 ⇒ `§6 #16` 未达成」，与同文件 §2.1（:60-67）及
    §6 #16（:392）的 `[CORRECTION]` 已补齐结论直接矛盾。实物复核：
    `docs/process/oauth-deployment.md` 存在（228 行）、`scripts/seed-debug.py:133
    def seed_oauth_client(...)` 存在。
  status: open
- id: F4
  severity: warning
  text: >-
    DG4 的依据陈述失实：P4-implementation.md:223 称「E2E 用表单」，实际
    `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts:188` 的 `form:` 只用于 `/oauth/token`；
    consent 提交走页面按钮（:175/:409），而探针类请求（:596/:604/:615）与全部
    `backend/tests/test_tpv0107_*.py`（如 test_tpv0107_csrf.py:136、oauth_as.py:146）
    以及 `scripts/measure-revocation-latency.py:134` 均用 `json=`。
    全仓未检到 form-encoded 的 consent 消费方 ⇒「两种编码都必须过」的第二个消费方不可证。
    裁定不变（实现是超集），但依据须修正。
  status: open
- id: F5
  severity: warning
  text: >-
    P4-implementation.md §3 的改动清单（52 文件）与 P4 commit 实际改动面（67 文件，
    `git diff --numstat a4e02aa8^..a4e02aa8 -- . ':!agate-workspace'`）差 15 个文件，
    未列入的是 `l2fix`/`csofix`/`mcpfix`/`b14-补齐` 四批的产物：
    `api/{teams,shares,stars}.py`、`services/star_service.py`、`api/rate_limit.py`、
    `tests/test_tpv0107_{csrf,l2_bypass,oauth_lifecycle,wellknown}.py`、
    `docs/process/oauth-deployment.md`、`packages/mcp-server/package.json`、
    `packages/mcp-server/tests/tpv0107_oauth.test.ts`、`scripts/{seed-debug.py,dev-server.sh}`、
    `.github/workflows/ci.yml`。P4 汇总只登记了 15 个 `dispatch_plan` 批次，四个修批
    （csofix/l2fix/mcpfix + 主 Agent 自补 b14）未作为批次登记。
  status: open
- id: F6
  severity: warning
  text: >-
    P4-implementation.md:399 的小计自相矛盾：「已达成 17 项（… 23 个判定点中 19 项达标）」。
    实测该表 23 行：状态为「已达成*」20 行、「由 P6 验收」2 行（#8/#15）、
    「已补齐」1 行（#16）⇒ 可达标 21 项、由 P6 承担 2 项。17 与 19 都无法由表格重算。
  status: open
- id: F7
  severity: warning
  text: >-
    AS 表数量口径漂移：P2-design.md:225/226（及 :605/:622/:625/:1477/:1643/:2020/:2132）
    声明「三表」（OAuthClient/OAuthGrant/OAuthToken），实现为四表——新增
    `oauth_consent_pending`（models.py:735、database.py:386）。P4 已改用「四表」口径
    （§3.1 #9/:113、#22/:131、#24/:133、:143），但该 3→4 的口径变更未在任何阶段登记为
    DESIGN_GAP/DEVIATION。隔离实例实测四表 `PRAGMA foreign_key_list` 均 `[]`，不违 BDD-28
    的两条判据（P1:519-524 只约束 client/grant/token 三表，测试
    test_tpv0107_oauth_as.py:110 同口径）。
  status: open
- id: F8
  severity: note
  text: >-
    P2 §6 #19 的同源校验依赖 `.agate-tmp/p2-arch-r3/verify_spec_derived.py`，而该目录被
    `.gitignore:105` 忽略（`git ls-files .agate-tmp` 为空）⇒ 脚本不入库，未来复跑会丢。
    本 P7 已复跑确认 12/12 PASS（见 §7.1）。
  status: open
- id: F9
  severity: note
  text: >-
    工作区存在未提交改动：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 有 +6 行
    （两处 `scrollIntoViewIfNeeded()`，用于让截图对准 Authorized Apps 区域），HEAD 版本
    （693 行）无该改动，工作区 699 行。P6 截图证据（screenshots/desktop_1280x800.png，
    11-30 16:34）确实呈现了该区域内容，说明证据由工作区版本产出。P8 前需决定是否提交，
    否则证据不可由 commit 复现。
  status: open
- id: F10
  severity: note
  text: >-
    `known-violations.md` 记录的 `god_file_count: 2` 与本次实测
    `check-maintainability.py` 输出的 `god_file_count: 0` 不一致——因该脚本是
    `git diff --cached` 驱动，本次无 staged 改动时按「git 通道不可用」跳过。
    两文件行数实测与登记一致（`oauth/store.py` 1124、`tpv0107_oauth.test.ts` 1045）。
    登记内容准确，非不一致；P8 提交时该检测会正常报 2。
  status: open
- id: F11
  severity: note
  text: >-
    P2 `packages:` 声明为 [peekview, mcp_server, frontend-v3, docs]，但实际改动面含
    `scripts/`（measure-revocation-latency.py / seed-debug.py / dev-server.sh）与
    `.github/workflows/ci.yml`，两者不在 packages 列表内且无独立版本槽
    （scripts/sync_versions.py:44-49 的 SOURCE_SLOTS 只有 pyproject / __init__ /
    frontend package.json / mcp package.json）。不影响 P8 bump 范围判定（见 §7.4）。
  status: open
- id: F12
  severity: note
  text: >-
    P4 §6 的行序为 1..17, 19, 20, 18（#18 排在 #20 之后）。该顺序与 P2 §6 完全一致
    （P2-design.md:1570 vs :1574），故 P4 是对 P2 的忠实转抄，不是转抄错位。
    仅记录为读者导航不便。
  status: open
- id: F13
  severity: note
  text: >-
    OAuth 端点限流（`api/rate_limit.py:70-90` 三个 provider + `main.py:485-487`
    运行时注入 `set_oauth_{token,consent,admin}_rate_limit(entries_limit)`）是 csofix 批的产物，
    未出现在 P4 §3 的 52 文件改动清单内（§3 表格内 `grep -c rate_limit` = 0）。
    实现本身在位且 `test_tpv0107_csrf.py:353 test_bdd_45_oauth_endpoints_are_rate_limited` 有红灯覆盖。
  status: open
---

# P7-consistency — TPV0107 跨文件一致性审查

> **审查范围**：P0–P6.5 全部产出 + `backend/peekview/{security,oauth,api,services}` 源码 + `docs/` 两份文档 + `packages/mcp-server` + `frontend-v3`。
> **审查方式**：逐条对照 + 机械复跑（脚本/测试/探针），不只读结论。所有判据附文件路径与行号或实测输出。
> **只读纪律**：本 P7 除本文件外未写任何文件；未做 git 写操作；未编辑源码/测试。`[PROD_NOT_TOUCHED]` 未触碰 `:8080` / `~/.peekview/` / pipx；所有探针使用 `PEEKVIEW_DEBUG_MODE=1` + `tempfile` 隔离实例。

## 结论摘要

| 项 | 结论 |
|---|---|
| DESIGN_GAP 配对 | **9/9**（P4 的 8 条 `DESIGN_GAP` + §5.4 那 1 条 `b4` 记录），零未配对 |
| SCOPE+ 闭环 | P1 侧 `[SCOPE+]` = **0**、`[SCOPE_RESOLVED]` = **0** ⇒ 无增补即闭环；P2 §7 自登记的 4 条全部已裁决（2 采纳 / 1 撤回 / 1 按实测更正） |
| 跨文件一致性 | BDD 45 = P6 45 PASS = judge 45/45 ✅；P2 §packages 与 P8 bump 范围需按 §7.4 的两产品口径 ✅；P4 实现路径与 P2 设计吻合（`security/` 6 功能模块 + `__init__`、`oauth/` 6 功能模块 + `__init__`、`decide()` 单一出口）✅ |
| 未决项清零 | P1 行首 `[NEED_CONFIRM]`/`[BLOCKER]`/`[DEVIATION-CRITICAL]` = **0**；3 处 `[BASELINE_CHANGE]` 均为已批准基线变更 |
| CODE-MAP | `[CODE_MAP_SYNC: 无 CODE-MAP.md，本项 N/A]` |
| 架构决策落点 | `decisions/` 不存在 ⇒ 本任务无跨任务决策待落，N/A；1 项建议待办（§6） |
| 实质不一致 | **7 条 WARNING + 6 条 NOTE**，均为**文档时效/完备性/依据陈述**问题，**无一条动摇实现或验收真实性**（详见 §8） |

## 1. DESIGN_GAP 配对（9/9）

计数口径复核（本 P7 亲跑）：

```
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-implementation.md        → 8
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-b8.md           → 4
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-b10.md          → 3
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-b13.md          → 1
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-l2fix.md        → 1  ← 只在批级文件
grep -rhcE '^\s*>?\s*-?\s*\[DESIGN_GAP:' P4-progress-mcpfix.md       → 3  ← 只在批级文件
```

P4-implementation.md 收录的 8 条与批级文件一一对应（`b8` 4 / `b10` 3 / `b13` 1）。**另 4 条只存在于批级文件**（`l2fix` 1、`mcpfix` 3），未进入 P4-implementation.md 的汇总计数——见 §8 的 F5 与 §7.5 的说明；`gate` 的 P4 散文计数口径只读 `P4-implementation.md` + `P4-implementation/`，故不影响配对判定，但这是「汇总未收全批级声明」的完备性缺口。

### 1.1 `b10-main-wiring` DG1 — master key 中间件死代码（P4:203）

[DESIGN_GAP: `main.py` 全局 master key 中间件的 `len(token.split(".")) != 3 and token == api_key` 是恒假死代码（注释写"3 段 JWT 就放行"，条件却要求"不是 3 段"），使"已设 master key 时携带合法会话 JWT 的一切请求被 401"；实现改为 `== 3 or token == api_key`，非 JWT 形态的 master key 行为不变]

[DESIGN_GAP_REVIEWED: DG1 — accepted（in_bdd，BDD-38 兼容面）] 现状实测 `grep -n "len(token.split" backend/peekview/main.py` → `380: if len(token.split(".")) == 3 or token == api_key:`。与 `P1 BDD-38`（P1-requirements.md:590「现有 API Key 客户端不受影响」）一致：非 JWT 形态的 `pv_`/master key 仍走 `token == api_key` 分支，行为未变。主 Agent 已在 `orchestrator-log.md:218` 明确采纳。

### 1.2 DG2 — `init_db(oauth_enabled=)` 两处都传（P4:209）

[DESIGN_GAP: `init_db(oauth_enabled=)` 在 `create_app` 与 `lifespan` **两处**都传；派发指引只点名前者，但 `lifespan` 是真实启动路径的同名调用，只改一处会使测试路径与生产启动路径行为分裂]

[DESIGN_GAP_REVIEWED: DG2 — accepted（in_bdd）] 实测 `grep -n "oauth_enabled" backend/peekview/main.py` → `94:`（lifespan）与 `206:`（create_app）两处均在位。`P4-progress-b10.md:44` 给出机理：「只改 lifespan 时测试侧仍 `no such table`，只改 create_app 则真实启动路径与测试路径行为分裂」。该裁决与 `P2 §6 #4`（OAuth 关闭时零路由）配套。

### 1.3 DG3 — `.well-known` 干净 404 落在 catch-all 内（P4:214）

[DESIGN_GAP: `.well-known` 的干净 404 落在 `serve_spa_catchall` 内而非独立路由；P2 §4 只要求"未知子路径不产生 Entry not found"，放在 catch-all 内可覆盖任意未知子路径且不新增路由条目、不影响 BDD-19 的 index 断言]

[DESIGN_GAP_REVIEWED: DG3 — accepted（in_bdd，BDD-18/BDD-19）] 实测 `backend/peekview/main.py:650` `if path == ".well-known" or path.startswith(".well-known/")` 在位（:648-649 为 BDD-18 注释）。`P1 BDD-19`（P1-requirements.md:459「新增 `.well-known` 路由不被 SPA catch-all 吞掉」）的扁平 `app.routes` 断言不受影响：catch-all 内分支不新增路由条目。

### 1.4 `b8-oauth-surface` DG4 — consent 请求体编码（P4:222）

[DESIGN_GAP: P2 未规定 consent 端点的请求体编码，实现同时接受 `application/json` 与 form-encoded（单测用 JSON、E2E 用表单），两种都必须过，未引入 Content-Type 分支上的行为差异]

[DESIGN_GAP_REVIEWED: DG4 — accepted（in_bdd，BDD-42/BDD-45）] 源码实测 `backend/peekview/oauth/server.py:89-102` `_read_consent_payload()`：`:95` 判 `"application/json" in content_type` 走 JSON，否则 `:101 await request.form()`。**裁定成立**（接受两种编码是 JSON 的超集，无行为分叉）。**但依据陈述有偏差**：P4 称「E2E 用表单」，实测 E2E 的 consent 提交走真实页面按钮（spec:175/:409），`form:` 仅用于 `/oauth/token`（spec:188）；探针请求（spec:596/604/615）与全部 `backend/tests/test_tpv0107_*.py` 都用 `json=` ⇒ form-encoded 的 consent 消费方在全仓不可证。详见 §8 的 F4。

### 1.5 DG5 — consent-context 状态码取 400（P4:227）

[DESIGN_GAP: P2 未规定 consent-context 的非法 client / 越权 scope 的具体状态码，实现取 `400`（对齐前端 spec 的 `error.code` 契约 `invalid_client` / `scope_forbidden`），未使用 `404`]

[DESIGN_GAP_REVIEWED: DG5 — accepted（in_bdd，BDD-42 七态）] 实测 `oauth/server.py:135` `_validation_error("invalid_client", …)`、`:145`/`:149` `scope_forbidden`；`exceptions.py:41` `ValidationError.status_code = 400`。错误体 `error.code` 可区分两态，且两态都要求已认证（`:167 user: User = Depends(require_non_oauth_auth)`）⇒ 不构成对未认证者的 client 枚举 oracle。与 `P1 BDD-42` 的 `invalid-client` / `scope-forbidden` 两态命名一致。

### 1.6 DG6 — `add_api_route` 扁平注册 `.well-known`（P4:233）

[DESIGN_GAP: `mount_oauth` 用 `add_api_route` 逐条扁平注册 `.well-known` 路由而非 `include_router`——FastAPI 0.138.0 的 `include_router` 把路由包进 `_IncludedRouter` 嵌套节点，导致 BDD-19 的扁平 `app.routes` 路径断言看不到 `/.well-known/*`]

[DESIGN_GAP_REVIEWED: DG6 — accepted（in_bdd，BDD-19）] 实测 `oauth/server.py:418-442`：`:430 app.add_api_route(...)` 用于 `.well-known` 两条，`:442 app.include_router(router)` 用于业务路由，双轨并存且注释（`:422-425`）写明理由。`P4 §6 #13` 另证 `.well-known` 落在 index 18/19 < catch-all index 23。

### 1.7 DG7 — admin client 管理端点失败码取 400（P4:239）

[DESIGN_GAP: P2 未规定 `POST /api/v1/admin/oauth/clients` 的失败状态码，实现取 `400`（`ValidationError`），落在 BDD-44 断言允许的 `{400,403,422}` 内]

[DESIGN_GAP_REVIEWED: DG7 — accepted（in_bdd，BDD-44）] 实测 `oauth/server.py:343/394/407` 三端点，`:349/:397/:411` 各一处 `Depends(require_admin)`（`grep -c "Depends(require_admin)"` = 3，与 `P2 §6 #17` 一致）；`test_tpv0107_oauth_lifecycle.py:393 assert r_pub_off.status_code in (400, 403, 422)` 为断言锚点。

### 1.8 `b13-frontend-settings` DG8 — `activeTab` 改双向 computed（P4:245）

[DESIGN_GAP: P2 未指定 `activeTab` 在 `route.query` 不响应式更新时的行为；实现把 `activeTab` 由纯 computed 改为 `tabOverride` ref + `watch(route.query.tab)` 重置的双向 computed，以确保 tab 点击后内容区立即切换]

[DESIGN_GAP_REVIEWED: DG8 — accepted（in_bdd，BDD-40/BDD-41）] 实测 `frontend-v3/src/views/SettingsView.vue:97` `const tabOverride = ref<TabName | null>(null)`、`:99-101` `watch(() => route.query.tab, () => { tabOverride.value = null })`、`:103-108` 双向 computed（getter 用 `tabOverride.value ?? route.query.tab`，setter 写 override + `router.replace`）。**本 P7 独立复跑回归**：`npx vitest run` t068-account-settings + t080-admin-route-guard + AuthorizedAppsTab + ConfirmDialog.escape → `4 passed (4) / 36 passed | 3 skipped`，未破坏既有 tab 语义（含 `?tab=` 回退与前进后退）。

### 1.9 §5.4 的 `b4` 记录 — DG9（已过期为「已修复」）

[DESIGN_GAP: P4-implementation.md §5.4（:289-372）记录 `api/teams.py` 等未透传 `Credential` ⇒ L2 完全旁路，只读 token 可 `PATCH`/`DELETE` 团队、可签发 share]

[DESIGN_GAP_REVIEWED: DG9 — accepted（in_bdd，BDD-30/I1 + BDD-31/I2）；**该记录已过期为「已修复」**]

**现状复核（本 P7 亲测，逐项）**：

| 断言（P4 §5.4 原文） | 现状实测 | 判定 |
|---|---|---|
| `backend/peekview/api/teams.py` 全文件 `credential` 引用数 = 0 | `grep -c credential` = **9**（:12 导入 + :38/:49/:62/:77/:90/:106/:121/:134 八条路由各一处） | 已修复 |
| `api/shares.py` 的 `credential` 引用数 = 0 | = **4**（:7 导入 + :35/:51/:69） | 已修复 |
| `api/stars.py` 的 `credential` 引用数 = 0 | = **3**（:7 导入 + :30/:45） | 已修复 |
| `services/star_service.py` 零 `decide`/`credential`，`list_starred` 无 `decide()` | `decide` = 2（:236 write / :296 read）、`credential` = 7 | 已修复 |
| `team_service.py:159-163` 恒走 `_fallback_credential` | `:161 decision = decide(cred, "read", resource=None)`，`cred = credential or _fallback_credential(...)` 仅在未传时兜底 | 已修复 |
| 空/只读 scope token 可 `PATCH`/`DELETE` 团队、可签发 share | `pytest tests/test_tpv0107_l2_bypass.py tests/test_tpv0107_access_decision.py::test_bdd_2…` → **5 passed**（含 13 路由全 403 用例与 SESSION_JWT 反向对照） | 已修复 |

**结论**：缺口本体已闭合，`decide()` 在 team/share/star 域现在拿到的是真实请求凭证。**唯一残留问题是 P4 文档时效**——§5.4 全文与 §2 第 5/6 行、§6 #12c 备注、§10 摘要第 2 条仍以现时缺陷语气描述，未就地标注「已修复」（§8 的 F1/F2/F3）。这是**文档标注缺口，不是实现缺口**，故不构成 gate BLOCKER。

### 1.10 配对小结

| 来源 | 条数 | 已配对 REVIEWED |
|---|---|---|
| `b8-oauth-surface`（DG4–DG7） | 4 | 4 |
| `b10-main-wiring`（DG1–DG3） | 3 | 3 |
| `b13-frontend-settings`（DG8） | 1 | 1 |
| §5.4 `b4` 记录（DG9） | 1 | 1 |
| **合计** | **9** | **9** |
| 未配对 | **0** | — |

> 附注：批级文件里另有 4 条 `DESIGN_GAP`（`P4-progress-l2fix.md:66`、`P4-progress-mcpfix.md:64/66/68`）未进入 `P4-implementation.md` 汇总。其中 `l2fix:66`（`unstar_batch` 的 `decide()` 置于空列表早退之前）与 `mcpfix:64`（`setupDownstreamOAuthMocks` 固件建模）已由实现与文档落定（实测 `star_service.py:236` 在 `:237 if not entry_ids` 之前；`docs/process/oauth-deployment.md:147-150` 已登记单用户约束与蓝绿竞态）。此 4 条属**汇总未收全**，不属实现偏离；已并入 §8 的 F5。

## 2. SCOPE+ 闭环

**P1 侧（结构化判据）**：`P1-requirements.md` 实测 `grep -c "SCOPE_RESOLVED\|\[SCOPE+\]"` = **0**；`grep -nE "^\s*\[?(NEED_CONFIRM|BLOCKER|DEVIATION-CRITICAL)\]?"` 零命中。⇒ **无 `[SCOPE+]` 增补即闭环**（无条目须 `[SCOPE_RESOLVED]`）。

**机械判据复核**：`python3 …/check-scope-resolved.py $TASK_DIR` → `GATE SCOPE: 结构化 scope_plus/scope_resolved 集合一致`，`exit 0`（本任务 `task_level = 2`，走结构化聚合面，两侧均为空集）。

**P2 侧自登记的 4 条范围变更全部已裁决**（`P2-design.md:1580-1586` 的自述 + 本 P7 逐条核对决策记录 `orchestrator-log.md`）：

| # | 内容 | 裁决 | 落点证据 |
|---|---|---|---|
| §7.1 | BDD-2 与 L4 统一化的"冲突" | **已撤回**（architect 推断错误，非真冲突） | `orchestrator-log.md:68`；实测 `entry_service.py:993` 的 `allow_local` 早退在 L4 之前，delete 列 3 格保持 200 |
| §7.2 | BDD-29 的 58+6 对照表交付阶段 = P4 | **已采纳** | `orchestrator-log.md:70`；`docs/architecture/authz-model.md:104-166` 实测 58 行、`:167-178` 6 行工具表 |
| §7.4 | 3 个 admin OAuth client 端点 + slug 保留字守卫 | **已采纳**（附 C1–C5 五条约束） | `orchestrator-log.md:99-100`；`oauth/server.py:343/394/407` + `entry_service.py:342` 派生式守卫 |
| §7.5 | P1 表四 team × 有效 JWT × write/delete 由 200 改 404 | **已按实测裁决**，主 Agent 亲自更正 P1 | `P1-requirements.md:158`（两格）+ `:162`（`[BASELINE_CHANGE]` 说明） |

⇒ **SCOPE+ 闭环成立**：无增补条目，4 条自登记变更均有裁决记录与落点证据，且未新增 BDD 编号（BDD 总数仍 45）。

## 3. 跨文件一致性

### 3.1 P1 BDD 数（45） vs P6 验收结果数（45 PASS）

| 判据 | 实测命令 | 结果 |
|---|---|---|
| `P1` BDD 标题数 | `grep -cE "^#### BDD-" P1-requirements.md` | **45**（BDD-1 … BDD-45，编号连续无缺） |
| `P1` 去重编号数 | `grep -oE "BDD-[0-9]+" P1-requirements.md \| sort -uV \| wc -l` | **45** |
| `P6` 结构化结果数 | P6 frontmatter `results` 反序列化 | **45**（`pass: 45` / `fail: 0`） |
| `P6.5` judge | `criteria_total: 45` / `criteria_passed: 45` / `bdd_pass: 45` / `bdd_fail: 0`，`verdict: pass` | **45/45** |

数量匹配 ✅。**逐条内容抽查**（不只看数量，回应 P7 卡片「常见错误 2」）：

| 抽查 BDD | P1 判据 | P6 证据 | 一致性 |
|---|---|---|---|
| BDD-2 | 48 格矩阵（P1:353） | `test_bdd_2_48_cell_matrix_and_allow_local_delete_preserved` 的 `expected_table4` 12 行 × 4 列，`team/valid = (200, 404, 200, 404)`（见 §7.3） | ✅ 格值逐格对应 |
| BDD-19 | `.well-known` 不被 catch-all 吞（P1:459） | `test_tpv0107_wellknown.py` + `main.py:650` 干净 404 + `.well-known` index 18/19 < catch-all 23 | ✅ |
| BDD-33 | MCP 与后端判别口径逐类一致（P1:555，含 `[BASELINE_CHANGE]` 排除 SESSION_JWT） | `server.ts:127-128` 显式 401 `Session JWT is not accepted…` | ✅ 变更已在代码落地 |
| BDD-41 | 桌面/移动双布局可达可操作（P1:607） | P6 双视口 E2E + 我独立查看的两张截图 | ✅（见 §3.4） |
| BDD-44 | seed 后「已授权应用」非空（P1:626） | `scripts/seed-debug.py:133 seed_oauth_client()` + `docs/process/oauth-deployment.md` §3.2 | ✅ |

### 3.2 P2 §packages 与 P8 bump 范围

`P2-design.md` frontmatter 实测：

```yaml
packages:
- peekview
- mcp_server
- frontend-v3
- docs
```

`orchestrator-log.md:42` 记录主 Agent 对该清单的显式裁决：「**未采纳**评审建议的 `[peekview, mcp_server]`，改为 `[peekview, mcp_server, frontend-v3, docs]`，并要求 §8.1 写明『独立发版单元仅 peekview/mcp_server 两个，frontend-v3/docs 无独立版本槽』」。

**给 P8 遵循的结论（本 P7 实测推导，非转述）**：

| 项 | 实测 | P8 应做 |
|---|---|---|
| `VERSIONS.json` 当前值 | `{"peekview": "0.28.0", "mcp_server": "0.12.0"}` | 两产品各自 bump |
| 版本槽（`scripts/sync_versions.py:44-49`） | 仅 4 处：`backend/pyproject.toml`、`backend/peekview/__init__.py`、`frontend-v3/package.json`（均 → peekview）、`packages/mcp-server/package.json`（→ mcp_server） | `frontend-v3` 随 peekview 版本，**无独立槽**；`docs` 无槽 |
| PV 改动判定（`Makefile` ship：`backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json`） | `git diff --quiet v0.28.0..HEAD -- …` → **exit 1（有改动）** | **bump peekview** |
| MCP 改动判定（`packages/mcp-server/`） | `git diff --quiet mcp-v0.12.0..HEAD -- packages/mcp-server/` → **exit 1（有改动）** | **bump mcp_server** |

⇒ **P8 须同时 bump 两个产品**；`packages` 声明与 bump 范围**一致**（`peekview`+`frontend-v3` → 一个 tag，`mcp_server` → 另一个 tag，`docs` 随代码库不单独发版）。缺口：`scripts/`（3 个文件）与 `.github/workflows/ci.yml` 在 packages 外且不在 `make ship` 的 PV 判定路径内（只认 `scripts/seed-data/`），见 §8 的 F11——不影响判定结果（`backend/` 已使 `PV_CHANGED=1`）。

### 3.3 P4 实现路径 vs P2 方案设计

| P2 声明 | P4/现状实测 | 一致性 |
|---|---|---|
| `security/` 六模块：`credential.py` / `grant_model.py` / `credential_limit.py` / `user_permission.py` / `resource_policy.py` / `access_decision.py`（P2:41,49,50,57,58,59 + 影响面 :180-196） | 6 个功能模块全部在位 + `security/__init__.py`（导出面）= 7 个 `.py` | ✅ |
| `oauth/` 六模块：`{starlette_adapter,grants,store}`（b7）+ `{server,wellknown,csrf}`（b8）（P2:88-98,2042） | 6 个功能模块全部在位 + `oauth/__init__.py` = 7 个 `.py` | ✅ |
| `decide()` 是 L4 唯一出口（P2 §6 #1） | `grep -rn "def decide(" backend/peekview/` = **1**（`security/access_decision.py:92`）；散写谓词 `is_public or is_admin\|not entry.is_public and not is_admin` = **0** | ✅ |
| `classify()` 是判别唯一出口（P2 §6 #2） | `grep -rn "_looks_like_jwt" backend/peekview/` = **0**；`grep -c "def classify(" security/credential.py` = **1** | ✅ |
| `auth.py` 内零 AS 代码（P2 §6 #3 / BDD-26） | `grep -rniE "oauth\|grant\|authorization_server" backend/peekview/auth.py` = **0** | ✅ |
| L4 内不出现 `is_admin`（P2 §6 #12） | `grep -c "is_admin" security/resource_policy.py` = **0** | ✅ |
| `USER_ACTIONS` / `ACTION_TO_SCOPE` 各 ≤1 定义（P2 §6 #12d） | 各 **1** 处：`user_permission.py:11`（从 `ACTION_TO_SCOPE` 派生）、`credential_limit.py:16` | ✅ |
| `security/` 下 `'expired'` 字面量 = 0（P2 §6 #12d） | `grep -rn "expired" security/*.py` 仅 3 处 `is_expired()` 方法名；带引号字面量 = **0** | ✅ |
| slug 守卫派生式（P2 §6 #18 / §7.4 C4） | `entry_service.py:342 reserved_slugs = frozenset(main_mod.FRONTEND_ROUTES) \| {"api","users","health"}`；`main.py:26-28` `FRONTEND_ROUTES = frozenset({"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"})` | ✅ 派生非硬编码 |
| AS 表无外键（P2 §5 MV-4 / BDD-28） | 隔离实例实测：`oauth_clients / oauth_grants / oauth_tokens / oauth_consent_pending` 四表 `PRAGMA foreign_key_list` 全为 `[]` | ✅（表数由 3→4，见 §8 F7） |
| 58 个业务 API 不增（Q13 / §6 #17） | OAuth 关闭实例 `create_app().openapi()` 操作数 = **58**（实测） | ✅ |

**唯一偏离**：AS 表数量口径 3→4（新增 `oauth_consent_pending`）。P4 已改口径、P2 未改，未登记为 DESIGN_GAP —— 见 §8 的 F7。该偏离不违 BDD-28（P1:519-524 只约束 client/grant/token 三表）。

### 3.4 P6 验收证据的可复现性抽查（UI 项）

我独立读取了两张 P6 截图（不经 subagent 转述）：

- `P6-evidence/screenshots/desktop_1280x800.png`（1280×800，11-30 16:34）：可见 `Authorized Apps` 为唯一 active tab（其它 tab 为 Profile / Security / API Keys / 用户管理），卡片内含应用标识 `Desktop Viewport App`、授权范围 `read · write`、授权时间 `11/30/2026, 04:34 PM`、右侧红字 `Revoke` 按钮。与 P6-acceptance.md:338 的文字描述**逐项吻合**。
- `P6-evidence/screenshots/mobile_390x844.png`（390×844，11-30 16:35）：对应 BDD-41 移动档。

⇒ BDD-40/41 的「截图可见」claim 有实物支撑，不是空断言。**但**截图由工作区版本 spec 产出（HEAD 版本缺 `scrollIntoViewIfNeeded`，见 §8 的 F9）。

## 4. 未决项清零

| 判据 | 实测命令 | 结果 |
|---|---|---|
| P1 行首 `[NEED_CONFIRM]` | `grep -nE "^\s*\[?(NEED_CONFIRM)" P1-requirements.md` | **0** |
| P1 行首 `[BLOCKER]` | 同上（BLOCKER） | **0** |
| P1 行首 `[DEVIATION-CRITICAL]` | 同上（DEVIATION-CRITICAL） | **0** |
| 全任务 `NEED_CONFIRM` 残留 | `grep -rn "^\s*\[NEED_CONFIRM\]\|^\s*- \[NEED_CONFIRM\]" *.md` | **0** |

**3 处 `[BASELINE_CHANGE]` 均为已批准基线变更，不是未决项**：

| # | 位置 | 内容 | 批准记录 |
|---|---|---|---|
| 1 | `P1-requirements.md:158`（表四 team × 有效 JWT × write 格） | 200 → **404** | `:162` **[BASELINE_CHANGE: 2026-11-29，主 Agent 批准]** |
| 2 | `P1-requirements.md:158`（表四 team × 有效 JWT × delete 格） | 200 → **404** | 同上（同一条说明覆盖两格） |
| 3 | `P1-requirements.md:559`（BDD-33） | 把 `SESSION_JWT` 排除于「逐类一致」适用范围 | **[BASELINE_CHANGE: 2026-11-30，主 Agent 批准]**（该收窄是**更严**而非更松，证据 `server.ts:127-128`） |

## 5. CODE-MAP 核对

`[CODE_MAP_SYNC: 无 CODE-MAP.md，本项 N/A]`

实测：`ls agate-workspace/agents/CODE-MAP.md` → `No such file or directory`；`agate-workspace/agents/` 下只有 `project.md`。P4-implementation.md:183-187 §3.6 亦明写「骨架 / CODE-MAP 机制不适用」，`P4` 正文 `[CODE_MAP_UPDATED]`/`[CODE_MAP_EXEMPT]` 标记数 = **0**（`count_code_map_lines(P4-implementation.md)` = 0）。

⇒ 本项目未采用 CODE-MAP 机制，P7 的 `code_map_new_files_count`/`code_map_reviewed_count` 均声明 **0**，两层校验按「机制未采用」跳过。P4「新增文件核对表」的等价信息由 §3.1/§3.2 的「新增 14 / 修改 14」显式清单承担（52 文件口径）。

## 6. 架构决策落点与过时标注

**核对结果：本任务无跨任务架构决策待落，N/A。**

实测：`ls agate-workspace/decisions/` → `No such file or directory`（目录不存在，非空目录）。⇒ 无既有决策可被本任务证伪，也无「已过时」标注缺失问题。

**建议待办（不在 P7 撰写，交由提出方在下一次 P2 前补写）**：

1. **四层合取式授权模型（L1 身份 → L2 凭证能力 → L3 账户权限 → L4 资源策略，`allow = Authority.ok ∧ credential_limit ∧ resource_policy`）**——它是本任务的核心架构判断（P2 §2.16 / `security/access_decision.py:92`），且**跨任务可复用**（任何新增端点都要按此收敛），建议落 `decisions/`。
2. **`decide()` 单出口 + `classify()` 单出口的「散写=0」判据**——可作为后继任务的机械门禁范式（P2 §6 #1/#2 已是该形态）。

## 7. 派发指引要求的额外实质核实（4 项）

### 7.1 复跑 `verify_spec_derived.py`（P2 的派生校验脚本）

```
$ cd backend && timeout 180s .venv/bin/python /home/kity/oclab/peekview/.agate-tmp/p2-arch-r3/verify_spec_derived.py
…
  [PASS] CHECK-10  openapi=58 ops, SPEC=27(endpoints)+2(account)+15(forbidden_for_oauth)+14(public)=58; 0 hallucinated, 0 missing, Z1 scope:forbidden ok
  [PASS] CHECK-11  Container 6/6 场景（非成员普通/admin 422、未知 team_id 422、个人 201、匿名+team 422、成员 201）全部符合
============================================================
RESULT: 12/12 checks PASS
[exit=0]
```

**结论：12/12 仍全 PASS**，与 P2 §6 #19 与 P4 §8 的声称一致。注意两点：

- 必须用 `backend/.venv/bin/python`（或 `cd backend` 后跑），否则 `ModuleNotFoundError: No module named 'peekview'`（我用系统 `python3` 首跑即复现该错误，非脚本缺陷）。
- CHECK-4 逐格比对 48 格、差异 0 格；CHECK-6 `resource_none` 四端点集与 SPEC 完全一致；CHECK-9 read≡download 档位谓词全等。这些都是**从 P1 表四与 P2 `<AUTHZ-SPEC>` 机械派生**再与实现对账，不是硬编码期望值。
- 该脚本位于 `.agate-tmp/`（`.gitignore:105` 忽略，`git ls-files .agate-tmp` 为空）⇒ **不入库**，见 §8 的 F8。

### 7.2 P2 §6 完成标志 #1–#20 vs P4-implementation.md 对照表

**ID 集合完全相等**（机械比对 P2-design.md:1528-1578 与 P4-implementation.md:376-398）：

```
P2 §6 ids (23): 1,2,3,4,5,6,7,8,9,10,11,12,12b,12c,12d,13,14,15,16,17,19,20,18
P4 §6 ids (23): 1,2,3,4,5,6,7,8,9,10,11,12,12b,12c,12d,13,14,15,16,17,18,19,20
missing in P4: (空)
extra  in P4: (空)
```

（P2 中 #18 排在 #20 之后，P4 保留同一顺序——见 §8 的 F12，属忠实转抄。）

**逐条状态与我的独立复核**：

| # | P2 判据 | P4 状态 | 本 P7 实测 | 判定 |
|---|---|---|---|---|
| 1 | `decide()` 唯一出口，散写 0 | 已达成（机械实测） | 散写谓词 = **0**；`def decide(` = 1 | ✅ |
| 2 | `classify()` 唯一出口 | 已达成（机械实测） | `_looks_like_jwt` = 0；`def classify(` = 1 | ✅ |
| 3 | `auth.py` 零 AS 代码 | 已达成（机械实测） | `grep -rniE` = **0** | ✅ |
| 4 | OAuth 关闭时零 oauth/well-known 路由 | 已达成（机械实测） | 隔离实例实测 `['/docs/oauth2-redirect']`（FastAPI 内建，非本任务路由）+ openapi 58 ops | ✅（注：需排除内建路由，P4 §5.1 第 5 项已登记该口径） |
| 5 | `.well-known/*` 三 Accept × 两配置全 200 JSON | 已达成（机械实测） | 由 `test_tpv0107_wellknown.py` + P6 E2E 覆盖；`main.py:328-329` 中间件放行面在位 | ✅ |
| 6 | Q16 6 行 + I1/I2/I3 正反例 | 已达成（由 P5 全量确认） | `test_z3_n10_r11_five_resource_kinds_and_share_admin_team`(:350)、`test_bdd_30`(:462)、`test_bdd_32`(:515) 均在位 | ✅ |
| 7 | `authz-model.md` 58 行 + 6 工具表 | 已达成（机械实测） | §4.2 序号 1–58 连续无缺；§4.3 6 行工具表（create_entry/publish_files/get_entry/list_entries/delete_entry/list_teams） | ✅ |
| 8 | E2E 双 project 全绿 + testid 作用域前缀 | **由 P6 验收** | `playwright.config.ts:24 Desktop Chrome` / `:30 Mobile Chrome`；spec 内 `.desktop-only`/`.mobile-only` 共 23 处；P6 日志末行 `15 passed`（**含 1 flaky**，见下） | ✅（附 flaky 说明） |
| 9 | `measure-revocation-latency.py` 四类撤销三字段 | 已达成（机械实测） | 脚本实测 5 条 kind：`api_key_revoke`(:296)/`share_revoke`(:367)/`oauth_grant_revoke`(:442,:531)/`oauth_client_disable`(:502)/`user_disable`(:616) —— 覆盖 BDD-20 的四类（Grant/API Key/用户禁用/Client 禁用） | ✅ |
| 10 | scopes 归一表 9 种输入表驱动 | 已达成（机械实测） | `test_bdd_31_normalize_scopes_9_state_matrix`（test_tpv0107_grant_protocol.py:62）在位 | ✅ |
| 11 | `user_permission` 全文仅 1 定义 | 已达成（机械实测） | = **1**（`security/user_permission.py:11` 起） | ✅ |
| 12 | L4 内无 `is_admin` | 已达成（机械实测） | = **0** | ✅ |
| 12b | L4 action 分档五条红灯 | 已达成（由 P5 全量确认） | `test_bdd_3_user_permission_team_owner_and_archived_five_subjects`(:586) 覆盖：团队 owner read 200 / download 200 / write 404 / delete 404（:653-660）+ archived 五主体（:673-679） | ✅ |
| 12c | 五类 kind 可判 + admin 5×404 + `resource=None` 4 端点 | 已达成（机械实测 + P5） | `decide(…, None)` 实测调用点 = `entry_service.py:628`、`team_service.py:161`、`share_service.py:87/174/223`、`star_service.py:236/296`、`files.py:177` —— **比 P4 登记的多出 star_service 两处**（正是 l2fix 的产物）；P4 备注的「`GET /stars`/`GET /teams` 收到伪造凭证」已过期（§8 F2） | ✅（备注需更新） |
| 12d | `USER_ACTIONS`/`ACTION_TO_SCOPE` 各 ≤1；`'expired'`=0 | 已达成（机械实测） | 各 1；带引号 `'expired'` = **0**（3 处均为 `is_expired()` 方法名） | ✅ |
| 13 | AS 路由在 catch-all 之前；`/oauth/authorize` 走 SPA | 已达成（机械实测） | P4 记录 index 18/19 < 23；本 P7 复核 `FRONTEND_ROUTES` 含 `oauth/authorize` | ✅ |
| 14 | `FRONTEND_ROUTES` 含 settings/oauth/authorize；双 Accept 均 200 HTML | 已达成（机械实测） | `main.py:26-28` 实测 6 项含两者 | ✅ |
| 15 | 确认页七态 + `ConfirmDialog` Escape | **由 P6 验收** | spec `test_bdd_42_consent_seven_states…`(:427)；`ConfirmDialog.escape.spec.ts` 本 P7 复跑 **3 passed** | ✅ |
| 16 | BDD-44 可执行（seed 后有内容） | **已补齐**（`[CORRECTION]`） | `seed-debug.py:133`、`oauth-deployment.md` 228 行（§3.2 授权链）均在位；P6 BDD-44 PASS | ✅ |
| 17 | 3×`require_admin` + 58 ops 不增 + 幂等 | 已达成（机械实测 + P5） | `grep -c "Depends(require_admin)" oauth/server.py` = **3**；openapi = **58** | ✅ |
| 18 | slug 守卫派生式 + 逐路由 | 已达成（机械实测） | `entry_service.py:342` 派生式；`test_c4_c5_create_entry_reserved_slug_guard_derived_from_frontend_routes` 通过 | ✅ |
| 19 | `verify_spec_derived.py` 12 项全 PASS | 已达成（机械实测） | 本 P7 复跑 **12/12 PASS**（§7.1） | ✅ |
| 20 | Z1 全集阻断 + Z2/Z4 Container + N10 Team 成员可读 | 已达成（由 P5 全量确认） | `test_z1` / `test_z2_z4` / `test_z3` 均在位；CHECK-11 的 Container 6/6 场景由 §7.1 复跑确认 | ✅ |

**只有一处需注意的口径差**：P4:399 小计的算术（「已达成 17 项 … 19/23 达标」）与表格实际分布不符——实测 23 行中「已达成*」20 行、「由 P6 验收」2 行（#8/#15）、「已补齐」1 行（#16）⇒ 可达标 21 项、由 P6 承担 2 项。见 §8 的 F6。

**E2E flaky 的处置状态**：`P6-evidence/logs/e2e-tpv0107-verifier.log` 末行 `15 passed` + `1 flaky`（`test_bdd_40` 首跑停在 `data-consent-state="unauthenticated"`，retry 通过）。P6-acceptance.md:359 已如实登记根因（并行 project 与 cleanupQueue 时序，已修 `resetCleanupQueue()` + `uniqueSuffix()`）并在 P6.5:276 被 judge 复述。**判为已登记，不阻断**；但它是 BDD-40 证据「稳定可复现」的唯一缺口，建议 P8 前再跑一遍确认稳定。

### 7.3 `test_bdd_2` 是否真的断言 team × write/delete = 404（P1 的 `[BASELINE_CHANGE]`）

**是，逐格硬断言，且我把期望值表与断言语句都读到了行级。**

- 期望值表：`backend/tests/test_tpv0107_access_decision.py:741`
  ```python
  ("team", "valid"): (200, 404, 200, 404),
  ```
  四元组语义 = (read, write, download, delete) ⇒ team × 有效 JWT = **200 / 404 / 200 / 404**，与 `P1-requirements.md:158` 的 `[BASELINE_CHANGE]` 两格（write 404、delete 404）**逐格一致**。
- 断言语句：同文件 `:781-784`
  ```python
  assert r_read.status_code  == exp_r,  f"{res_kind}/{cred_key} read"
  assert r_write.status_code == exp_w,  f"{res_kind}/{cred_key} write"
  assert r_dl.status_code    == exp_dl, f"{res_kind}/{cred_key} download"
  assert r_del.status_code   == exp_del,f"{res_kind}/{cred_key} delete"
  ```
  即 write/delete **不是**「in (…)」宽松断言，而是与期望值精确等值比较 ⇒ 若实现退回 200，该测试必红。
- 另一配置分支（已设 master key）另有针对性断言：`:793` `assert (await ac.delete(...)).status_code == 401`（匿名被中间件拦）与 `:794` `assert (await ac.delete(..., headers=a_hdr)).status_code == 404`（合法 JWT 仍 404）。
- **本 P7 复跑**：`pytest tests/test_tpv0107_access_decision.py::test_bdd_2_48_cell_matrix_and_allow_local_delete_preserved tests/test_tpv0107_l2_bypass.py` → **5 passed / exit 0**。

⇒ `[BASELINE_CHANGE]` **确实在测试中落地**，且 `verify_spec_derived.py` 的 CHECK-4（从 P1 表四机械解析 48 格）也独立确认「差异 0 格」，两条独立路径互证。

### 7.4 P8 的 bump 范围（主 Agent 未核对的项）

见 §3.2 的完整推导。一句话结论：**`peekview` 与 `mcp_server` 两产品都须 bump 当前版本之上**；`frontend-v3`/`docs` 无独立版本槽（随 peekview 版本）；`VERSIONS.json` 当前 `0.28.0` / `0.12.0`。`bump_type` 字段在本任务 P2 frontmatter 中**未声明**（`grep -n "bump_type" P2-design.md` 零命中），P8 需按 P1/P0 的变更性质自行判定（本次为**新增功能 + 既有缺陷修复 + 兼容性保持**，建议 minor）。

## 8. 发现的实质不一致（13 项，均不阻断）

> 严重度说明：本任务无 `blocker` / `deviation_critical`。以下均为 **warning（文档时效/完备性/依据陈述）** 或 **note（记录性质）**，不改变任何 BDD 判定，也不构成 gate 阻断项。逐条已在 frontmatter `findings` 结构化登记（7 warning + 6 note = 13）。

### 8.1 WARNING 级（7 条）

| # | 不一致 | 锚点（文件 + 行号 / 实测） | 对验收的影响 |
|---|---|---|---|
| **F1** | §5.4 的 `b4` 记录已过期为「已修复」，但 P4 原文**无任何就地标注** | 实测 `awk 'NR>=289&&NR<=372' P4-implementation.md \| grep -E '已修复\|已过期\|l2fix\|CORRECTION'` = **零命中**；对比同文件 §2.1（:62）与 §6 #16（:392）**都**有 `[CORRECTION]` 标注 | 无（实现已修复）。风险在 P8 发布说明可能把「只读 token 可删团队」当现时缺陷写出 |
| **F2** | §6 #12c（:387）与 §6 小计（:400）仍称 `GET /stars`/`GET /teams` 的 `decide()` 收到伪造全权凭证 | 现状 `star_service.py:296 decide(cred, "read", None)`、`team_service.py:161 decide(cred, "read", resource=None)`，`cred` 来自路由透传（`api/stars.py:30,45`、`api/teams.py:38-134`） | 无 |
| **F3** | §10 三行摘要第 2 条（:477）仍写「`§6 #16` 未达成」，与同文件 §2.1/§6 #16 的已补齐结论**直接矛盾** | `docs/process/oauth-deployment.md` 存在（**228 行**）；`scripts/seed-debug.py:133 def seed_oauth_client` | 无（BDD-44 P6 已 PASS）。风险是摘要被单独引用时误导 |
| **F4** | DG4 的依据「E2E 用表单」在当前仓库不可证 | `spec:188` 的 `form:` 只服务 `/oauth/token`；consent 走页面按钮（:175/:409），探针用 `data:`（:596/604/615，Playwright 默认 JSON）；全部 `test_tpv0107_*.py` 用 `json=`；`measure-revocation-latency.py:134` 用 `json=` | 无（实现接受两编码是超集）。但「必须过」的第二消费方不存在 ⇒ 该 DESIGN_GAP 的真实动因可能是防未来回归，而非当前测试需求 |
| **F5** | §3 改动清单 52 文件 vs P4 commit 实际 **67** 文件；且 4 个修批（csofix/l2fix/mcpfix + 主 Agent 自补 b14）未作为批次登记 | `git diff --numstat a4e02aa8^..a4e02aa8 -- . ':!agate-workspace' \| wc -l` = 67（其中 A=23 / M=44）；未列 15 个文件（见 frontmatter F5 明细）。另批级文件里 4 条 `DESIGN_GAP`（l2fix 1 + mcpfix 3）未进汇总 | 无（改动面由 git 为唯一真相）。但「52 文件」这个数字在 P4 内部被反复引用（:96/:476/:477），已失准 |
| **F6** | §6 小计算术与表格不符：「已达成 17 项 … 23 判定点中 19 项达标」 | 实测 23 行：`Counter({'已达成（机械实测）': 15, '已达成（由 P5 全量确认）': 3, '由 P6 验收': 2, '已达成（机械实测 + 由 P5 确认）': 2, '已补齐': 1})` ⇒ 已达成 20、由 P6 承担 2、已补齐 1 | 无（逐行状态本身准确）。小计数字不可重算 |
| **F7** | AS 表数量口径 3→4 未登记 | P2:225/226（及 :605/:622/:625/:1477/:1643/:2020/:2132）写「三表」；实现新增 `oauth_consent_pending`（models.py:735、database.py:386）；P4 已改「四表」（:113/:131/:133/:143） | 无（BDD-28 只约束三表，P1:519-524；测试 `test_tpv0107_oauth_as.py:110` 同口径）。但 P2 的「三表」已成为对实现的低估 |

### 8.2 NOTE 级（6 条，记录性）

| # | 事项 | 锚点 |
|---|---|---|
| **F8** | P2 §6 #19 的同源校验脚本在 `.gitignore:105` 忽略的 `.agate-tmp/` 下，**不入库** ⇒ 未来复跑会丢 | `git check-ignore -v .agate-tmp/p2-arch-r3/verify_spec_derived.py` → `.gitignore:105:.agate-tmp/`；`git ls-files .agate-tmp` = 空 |
| **F9** | 工作区有未提交的 E2E spec 改动（+6 行 `scrollIntoViewIfNeeded`），P6 截图由该版本产出 | `git status --porcelain` → ` M frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`；HEAD 版本 693 行 / 工作区 699 行；`git show HEAD:…spec.ts \| grep -c scrollIntoViewIfNeeded` = 0 |
| **F10** | `known-violations.md` 的 `god_file_count: 2` 与本次实测 0 不一致，但**登记内容准确**（脚本是 `git diff --cached` 驱动，无 staged 改动时跳过） | `check-maintainability.py $TASK_DIR` → `WARNING: git 通道不可用，本轮跳过` + `god_file_count: 0`；两文件行数实测 1124 / 1045，与登记一致 |
| **F11** | `scripts/`（3 文件）与 `.github/workflows/ci.yml` 在 P2 `packages` 外，且 `make ship` 的 PV 判定只含 `scripts/seed-data/` | `Makefile` ship 的 `git diff --quiet … -- backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json`；`sync_versions.py:44-49` 无 scripts 槽。不影响判定结果（`backend/` 已使 PV_CHANGED=1） |
| **F12** | P4 §6 行序 `…17, 19, 20, 18`——**与 P2 完全一致**，是忠实转抄而非错位 | P2-design.md:1570（#20）vs :1574（#18）；P4:398（#20）vs :374（#18）|
| **F13** | OAuth 端点限流（`api/rate_limit.py:70-90` 三 provider + `main.py:485-487` 运行时注入）是 csofix 批的产物，P4 §3 未列该文件 | `grep -c rate_limit` 在 P4-implementation.md 中仅见于 §3 以外的上下文（`:96-185` §3 表内 = 0）；`main.py:485 set_oauth_token_rate_limit(entries_limit)` 实测在位 |

## 9. 六项检查逐项结论

| # | 检查项 | 结论 | 关键锚点 |
|---|---|---|---|
| 1 | **DESIGN_GAP 配对** | ✅ **通过（9/9，零未配对）** | P4 的 8 条（`b8` 4 / `b10` 3 / `b13` 1，P4-implementation.md:203/209/214/222/227/233/239/245）+ §5.4 的 `b4` 记录 1 条（:289-372）逐条转抄并配 `[DESIGN_GAP_REVIEWED]`；§1 逐条给复核证据（`main.py:380`、`oauth/server.py:89-102/135/430`、`SettingsView.vue:97-108`、`api/teams.py` 9 处 credential） |
| 2 | **SCOPE+ 闭环** | ✅ **通过（无增补即闭环）** | P1 实测 `[SCOPE+]`=0 / `[SCOPE_RESOLVED]`=0；`check-scope-resolved.py` → `结构化 scope_plus/scope_resolved 集合一致` exit 0；P2 §7 的 4 条自登记变更全部有裁决记录（`orchestrator-log.md:68/70/99`、`P1-requirements.md:158/162`） |
| 3 | **跨文件一致性** | ✅ **通过（附 1 项口径差）** | `P1 BDD` 45 = `P6` results 45 = judge 45/45；`P2 §packages` = peekview/mcp_server/frontend-v3/docs，P8 须同 bump 两产品（§3.2）；`P4 implementation` 路径与 P2 设计吻合：`security/` 6 功能模块+`__init__`、`oauth/` 6 功能模块+`__init__`、`decide()` 单一出口（`access_decision.py:92`）、散写谓词 0、`auth.py` AS 零代码。口径差 = AS 表 3→4（F7） |
| 4 | **未决项清零** | ✅ **通过** | P1 行首 `[NEED_CONFIRM]`/`[BLOCKER]`/`[DEVIATION-CRITICAL]` = 0；3 处 `[BASELINE_CHANGE]`（P1:158 ×2 格 + :559）均为主 Agent 已批准，非未决 |
| 5 | **CODE-MAP 核对** | ⊘ **N/A** | `[CODE_MAP_SYNC: 无 CODE-MAP.md，本项 N/A]`——`agate-workspace/agents/CODE-MAP.md` 不存在（该目录只有 `project.md`）；P4 `[CODE_MAP_UPDATED]`/`[CODE_MAP_EXEMPT]` 标记数 = 0；两计数声明 0/0，两层校验按「机制未采用」跳过 |
| 6 | **架构决策落点与过时标注** | ⊘ **N/A（附 2 项待办）** | `agate-workspace/decisions/` 不存在 ⇒ 无跨任务决策待落、无既有决策被证伪需标注；待办：①「四层合取式授权模型」建议落 `decisions/`；②「`decide()`/`classify()` 单出口 + 散写=0」可作后继门禁范式 |

## 10. 审查结论

**P7 一致性检查通过。** `blocker_count = 0`、`deviation_critical_count = 0`、`DESIGN_GAP 配对 9/9`、`SCOPE+ 闭环`、六项检查全部有结论且逐条附锚点。

发现的 13 项问题**全部是文档时效/完备性/依据陈述层面**（7 WARNING + 6 NOTE），**无一条动摇实现正确性或 P6 验收真实性**：

- 实现层面的实质一致性（`decide()` 单出口、`classify()` 单出口、L2∧L3∧L4 合取在 team/share/star 域已真正生效、48 格矩阵、58 ops 不增、四表无外键、slug 守卫派生式）全部经机械复跑确认。
- `P2` 的 `<AUTHZ-SPEC>` 与实现仍同源（`verify_spec_derived.py` 12/12 PASS）。
- `P1` 的 3 处 `[BASELINE_CHANGE]`（含 team×write/delete → 404）在测试中**精确等值断言**落地，非宽松断言。

**给主 Agent / P8 的 3 条建议（本 P7 不代改，只列待办）**：

1. **F1/F2/F3 就地标注**：P4-implementation.md 的 §5.4 / §6 #12c / §10 摘要三处需补「已由 `p4-l2fix` 修复」的就地标注（否则 P8 发布说明有抄错风险）。这与 §2.1/§6 #16 已有的 `[CORRECTION]` 体例一致。
2. **F8 入库或改写判据**：`verify_spec_derived.py` 是 P2 §6 #19 的唯一机械判据载体，但被 `.gitignore:105` 排除。要么入库（建议），要么在 `known-failures.md`/DEBT 登记「该判据不可由 commit 复现」。
3. **F9 决定是否提交**：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 的 +6 行 `scrollIntoViewIfNeeded` 是 P6 截图证据的复现前提，建议随 P7/P8 一并提交。

---

## 主 Agent 对 P7 发现项的处置（2026-11-30）

P7 报告了 13 项不一致（7 WARNING + 6 NOTE，无 blocker / 无 deviation_critical）。以下是主 Agent 的逐项处置：

| 编号 | 性质 | 处置 |
|---|---|---|
| **F1** | P4 §2（第 5/6 行）与 §5.4 仍以「现时缺陷」语气描述 `teams`/`shares`/`stars` 未透传 credential，而同一 P4 commit 内已由 `p4-l2fix` 修复 | **已修**：§5.4 标题改 `✅ [CORRECTION 2026-11-30]` 并在节首加 4 行说明（含修复后实测：teams 9 / shares 4 / stars 3 处 credential、空 scope token 四端点全 403）；§2 两行补「已由 p4-l2fix 补齐」括注 |
| **F3** | §10 摘要第 2 条仍写「`§6 #16` 未达成」 | **已修**：改为「当时未达成；[CORRECTION] 随后已补齐，现为已达成」 |
| **F5** | §3 改动清单写 52 文件，实测 P4 commit 为 67 | **已修**：改为 **67 文件**并注明 `git diff --numstat a4e02aa8^..a4e02aa8 -- . ':!agate-workspace'` = 67，说明差额来自同 commit 内并入的 `p4-l2fix`/`p4-csofix`/`p4-mcpfix` 与自补 `b14` |
| **F6** | §6 小计算术不可由表格重算 | **已修**：改为「按上表逐行数」= 已达成 20 · P5/P6 承担 2（#8、#15）· #16 已补齐 |
| **F4** | DG4 的依据「E2E 用表单」不成立（`form:` 只服务 `/oauth/token`） | **已修**：DG4 依据改为「实现同时接受两种编码是为兼容单测（JSON）与浏览器（form）两条既有调用路径；裁定不变（超集无害）」 |
| **F8** | `verify_spec_derived.py` 在被 `.gitignore` 忽略的 `.agate-tmp/` 下，不入库（P2 §6 #19 的唯一机械判据载体） | **已修**：移入 `backend/tests/spec_derived/verify_spec_derived.py` 并入库；ruff 通过；复跑 **RESULT: 12/12 checks PASS** |
| **F9** | E2E spec 的 `scrollIntoViewIfNeeded` 改动未提交，而 P6 截图由该版本产出 | **已修**：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 与本轮一并提交，使 P6 截图可由 commit 复现 |
| F2/F7/F10–F13 | 文档表述/口径/完备性 NOTE | **登记**：不影响实现与验收真实性，详见 P7 正文；其中 F5 提到的「4 条批级 DESIGN_GAP 未进 P4 汇总」已在下方登记 |

### 关于「4 条批级 DESIGN_GAP 未进 P4 汇总」（F2 相关）

P7 指出另有 4 条 `[DESIGN_GAP]` 只存在于批级文件（`P4-progress-l2fix.md` 1 条 + `P4-progress-mcpfix.md` 3 条），
未进入 `P4-implementation.md` §4 的汇总表。处置：**不追改 P4 汇总计数**（gate 以 `P4-implementation.md` 的 8 条为准，
已在 `P7` 正文配 8 组 `DESIGN_GAP_REVIEWED` + 1 组 §5.4 过期项），但在此显式登记这 4 条的来源与内容，
以免后续读者以为它们无人复核：

| 来源 | 条数 | 内容摘要 |
|---|---|---|
| `P4-progress-l2fix.md:66` | 1 | `unstar_batch` 的 `decide()` 必须放在 `if not entry_ids` 早退**之前**，否则空体/非空体形成可区分信号（违 I2） |
| `P4-progress-mcpfix.md:64/66/68` | 3 | ① B1 修法使单 MCP 实例只能服务一个用户（配置 refresh token 的属主）；② 多实例共享同一 refresh token 无法完全串行，缓解为落盘重读+重试；③ P3 的 `setupDownstreamOAuthMocks` 原把 `/auth/me` 建模为「认不出入站 `at_`」，已改为「真实签发 token 可解析」 |

这 4 条均已在实现中落实（`star_service.py` 的 decide 位置、`oauth-deployment.md` §4.0 的三个行为说明、
MCP 测试 mock 已忠实），P7 复核通过。
