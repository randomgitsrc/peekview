---
phase: P2
task_id: TPV0107
type: review
parent: P2-design.md
trace_id: TPV0107-P2-review-design-r2-20261129
status: approved
created: '2026-11-29'
agent: plan-design-review
reviewed_file: P2-design.md
reviewed_md5: 0fbef1cbf7918508518cc4d1fcbfdd84
reviewed_bytes: 227160
reviewed_lines: 2026
reviewed_mtime: '2026-11-29 11:44:54'
review_scope: UI / frontend design only (round 2)
ui_render_shape: layout
dimensions_scored:
  布局结构: 8
  交互行为: 8
  视觉呈现: 8
blocking_count: 0
warning_count: 3
---

# P2 设计复审（第 2 轮）— UI / 前端设计部分（plan-design-review）

## 0. 评审对象与范围

| 项 | 值 |
|---|---|
| 评审对象 | `P2-design.md`（Z4 定点同步后定稿版；针对 r2+r3 复审并经核验确认 `## UI 设计` 节逐字节未变） |
| 指纹 | md5 `0fbef1cbf7918508518cc4d1fcbfdd84` / **2026 行** / **227160 B** / mtime **2026-11-29 11:44:54**（已用 `md5sum` / `stat` / `wc -l` 实测确认；`## UI 设计` 节现位于 `:1622-1891`，其 md5 实测 `d9f278564ae9ec9609fd60c48e3b9a8f` 与 r3 版 `24d62c969e23f9a713aacf75c6ad9b46` 逐字节一致，`§1.1 M4`、`§4.3`、`§6` #13–#18 与 `dispatch_plan` 的 `b12`/`b12b`/`b13`/`b14` 均未受后端 `<AUTHZ-SPEC>` Z1–Z4 修订影响） |
| 复审基准 | 首轮 `P2-review-design.md`（md5 `aacb42be…`，`rejected`：B-1 / B-2 / B-3a / B-3b + 11 WARNING，布局 6 / 交互 3 / 视觉 5） |
| 评审范围 | `## UI 设计`（`:1543-1812`）、`§1.1 M4`（`:113-124`）、`§1.2`/`§1.3` 前端项、`§2 Q8`/`Q10`、`§4.2`/`§4.3`、`§6` #13–#18、`§7.4`、`§8` 前端批次、`P1-requirements.md` §3.11–§3.13（BDD-40–45） |
| 形态 | `layout`（布局型，与 P1 `ui_render_shape: layout` 一致 ⇒ 启用**布局 / 交互 / 视觉**三组维度；渲染正确性与动效时序维度不适用） |

**环境标记**：`[PROD_NOT_TOUCHED]` — 本轮复审仅做文件直读、源码 grep/检查与只读指纹/frontmatter 校验，未启动任何服务、未触碰 `:8080` / `~/.peekview/` / pipx。

---

## 1. 结论

**`status: approved`** — **0 个阻塞问题**，4 条首轮阻塞项（B-1 / B-2 / B-3a / B-3b）**全部实质修复**；11 条 WARNING 中 8 条完整解决、3 条基本解决带极小残留（另附 2 条 P4 实现提醒，均不构成阻塞）。

| 维度组 | 首轮得分 | 本轮得分 | 变化与依据 |
|---|---|---|---|
| **布局结构** | 6/10 | **8/10** | +2：补齐三候选权衡（卡片/表格/行列表）、路由归属决策、`.desktop-only`/`.mobile-only` 作用域、`seed-debug.py` 链路与组件选型；扣 2 分因 `:1654`/`:118`/`:450` 残留 3 处旧文及 `listGrants` item 字段未单列 I/O 表 |
| **交互行为** | 3/10 | **8/10** | +5：授权确认页补全七态表 + `data-consent-state` 根锚点、撤销失败悲观回滚裁决、`ConfirmDialog` Escape 实测纠错并纳入 `b13`（8 消费点零冲突）、44px 触摸覆盖、交互三候选权衡；扣 2 分因 `ConfirmDialog` 焦点归还/陷阱与 `.tab-btn` `:focus-visible` 仍属既有未修项 |
| **视觉呈现** | 5/10 | **8/10** | +3：DOM 度量修复（`scrollWidth <= clientWidth` + 重叠断言 + 三档视口锚定）、对比度纠偏（元信息改 `--c-text-secondary` 7.26/5.25，撤销改 `secondary` + `--c-error` 7.71/5.36，danger 2.52 诚实登记）、type scale 与间距 token 锚定具体行、`useToast` 3s 偏离诚实登记；扣 2 分因 `:1654` 残留 `--content-max`、`:1657` 残留行号 `:263` 及纵溢未单列 |

---

## 2. 首轮 4 条阻塞项核实（4/4 已解决）

### B-1 · `/oauth/authorize` 双重归属（已解决）

- **设计落点**：`## UI 设计` → `### 路由归属决策` → `#### B-1`（`:1578-1605`）与 `§6` #13/#14（`:1369-1370`）。
- **核实要点**：
  1. **三候选与权衡**：明确给出 A（SPA 壳 + fetch 上下文）/ B（AS 直接返 HTML + 内联 script）/ C（AS 302 `/oauth/consent#token`）三候选及取舍理由，选定 **A**（消除第二前端且规避 `main.py` CSP `script-src 'self'` 内联限制）。
  2. **四行归属表**：`GET /oauth/authorize` 归 SPA（在 `FRONTEND_ROUTES` 内，返 `index.html` 挂载 `OAuthConsentView`）；`GET /api/v1/oauth/consent-context` 归 AS（校验参数 + 建 pending 行 + 返回 JSON `{client_name, client_id, scopes[], csrf_token, expires_at}`）；`POST /api/v1/oauth/authorize/consent` 归 AS（校验 `X-CSRF-Token` + `Origin`，消费 pending 行并返 `{redirect_to}`）；`/oauth/token`·`/oauth/revoke`·`/.well-known/*` 归 AS。
  3. **与源码流转核对（无死锁、无循环重定向）**：
     - `main.py:435-444` 在 `create_app` 内注册业务 router，优先于 `_setup_static_files`（`:563`）与 `serve_spa_catchall`（`:599`）；AS 端点全部挂在 `/api/v1/oauth/*`、`/oauth/token|revoke`、`/.well-known/*`，与 SPA 路径 `/oauth/authorize` 零重叠。
     - `frontend-v3/src/router.ts:102-122` 的 `beforeEach` 守卫仅拦截 `/`、`/publish`、`/settings`、`/stars`、`/teams`，**不拦截 `/oauth/authorize`**，因此匿名访问 `/oauth/authorize` 会直接挂载 `OAuthConsentView` 并进入 `unauthenticated` 态唤起 `LoginDialog`，无重定向死循环。
  4. **`FRONTEND_ROUTES` 精确值**：`{"", "explore", "login", "settings", "settings/apikeys", "oauth/authorize"}`（`:118`, `:1594`）。
- **结论**：BDD-42 / BDD-43 / BDD-45 在此归属下逻辑自洽、可执行。**（注：`P2-design.md:118` 与 `:450` 仍遗留 r1 旧文表述，见 §5 提醒，已被 `:1578-1605` 权威节覆盖，不构成阻塞。）**

### B-2 · `/settings` 未登记 `FRONTEND_ROUTES`（已解决）

- **设计落点**：`§1.1 M4`（`:118`）、`§7.4`（`:1458-1495`）、`§6` #14/#18（`:1370`, `:1381-1385`）、`## UI 设计` `#### B-2`（`:1555-1576`）。
- **核实要点**：
  1. `"settings"` 与 `"oauth/authorize"` 均已列入 `FRONTEND_ROUTES`，`Accept: application/json` 与 `Accept: */*` 访问 `/settings`（含 `?tab=authorized-apps`）及 `/oauth/authorize` 均走 SPA 返回 `200 text/html`，不再落入 `resolve_entry_raw` 报错 `Entry not found`，BDD-43 两半判据均可过。
  2. **slug 碰撞与守卫**：已评估 `models.py:26` 正则与 `scripts/seed-data/`（24 项均随机 slug）；§7.4 C4/C5（主 Agent 已裁决采纳）规定 `create_entry` 仅在自定义 `if slug:` 分支校验 `frozenset(FRONTEND_ROUTES) | {"api", "users", "health"}`（派生自 `FRONTEND_ROUTES`，并用 monkeypatch 断言验证非硬编码），不误伤随机生成的 slug 与既有测试。

### B-3a · 授权确认页七态 + `ConfirmDialog` Escape 修正（已解决）

- **设计落点**：`## UI 设计` `#### 授权确认页状态表`（`:1673-1689`）、`#### 可访问性事实修正`（`:1691-1705`）、`§1.2`（`:154`）、`§4.3`（`:1322-1331`）、`§6` #15（`:1371`）、`§8` `b13`（`:1645`, `:1832`）。
- **核实要点**：
  1. **七态表完备性**：完整覆盖 ① `unauthenticated`（不渲染同意/拒绝按钮，调既有 `LoginDialog`）② `invalid-client`（不渲染按钮/client 名，不跳转非法 `redirect_uri`）③ `scope-forbidden`（禁止将不可授予 scope 渲染成可勾选项）④ `already-granted`（信息条提示，同意复用/更新既有 grant 行保 BDD-40 计数）⑤ `loading`（骨架，无按钮）⑥ `load-failed`（含原因与重试 `oauth-consent-retry`，符合 `DESIGN.md:314`）⑦ `submitting`/`approved`/`denied`（两按钮同时 disabled + spinner，跳转用服务端 `{redirect_to}`，失败停留本页显示 `oauth-consent-submit-error`），外加 `ready` 正常态。引入根属性 `data-consent-state` 作为唯一状态断言锚点，消除按按钮存在性反推状态的脆弱断言。
  2. **`ConfirmDialog` Escape 源码复核（8 个消费点全扫描）**：
     - 实读 `ConfirmDialog.vue`（135 行）确认当前确实无任何 `keydown`/Escape 处理；设计已诚实修正首轮不实断言，将该改动明确列入 `b13`（给 `.confirm-dialog` 加 `@keydown.escape="cancel"` + `tabindex="-1"`）。
     - 全仓 `grep -rn "ConfirmDialog\|keydown\|escape" frontend-v3/src --include=*.vue` 逐一核对 8 个消费点：
       - `UserManagerTab.vue` / `EntryDetailDialogs.vue` / `StarManageView.vue` / `TeamsView.vue`：无任何 `keydown` 绑定；
       - `ApiKeySettingsTab.vue:73` / `ApiKeyListView.vue:86`：仅输入框 `@keydown.enter`；
       - `EntryListView.vue:20,75`：仅 tablist 与搜索框 `@keydown`；
       - `VisibilityMenu.vue:244`：虽有 `document.addEventListener('keydown', handleKeydown)`，但 `:231` 首行 `if (!isOpen.value) return`，且打开确认弹层前 `:201` 已设 `isOpen.value = false`，两者无冲突。
     - 明确界定焦点归还与焦点陷阱不在本次修改范围内（`:154`, `:1705`），防止 P4 顺手扩边。

### B-3b · BDD-44 seed 口径可执行性（已解决）

- **设计落点**：`## UI 设计` `#### B-3b`（`:1606-1649`）、`§7.4 C1–C3`（`:1458-1491`）、`§6` #16/#17（`:1372-1376`）、`§8` `b8`/`b12b`/`b14`（`:1826-1840`）。
- **核实要点**：
  1. **链路闭合**：`scripts/seed-debug.py`（实读 `:156-304` 确认纯 HTTP 脚本，且 `alice` 为首个注册用户即 `is_admin=True`）在 `main()` 末尾调 `POST /api/v1/admin/oauth/clients`（`b8` 交付于 `oauth/server.py`，`Depends(require_admin)`，幂等 201/200，不计入 Q13 58 个业务 API）创建 `client_id=mcp` public client；`docs/process/oauth-deployment.md`（`b14`）提供完整可粘贴 PKCE authorize URL；人工登录 `alice` 完成一次同意授权 → `oauth_grants` 落库 → `/settings?tab=authorized-apps` 非空且可撤销。
  2. `client_registration`（`disabled` / `dynamic` / CIMD 不实现）三档语义与 `.well-known` `registration_endpoint` 省略行为已写清；`dispatch_plan` 批依赖已加 `b14 ← b8`，无循环依赖。

---

## 3. 首轮 11 条 WARNING 核实明细

| # | 上轮问题 | 本轮核实状态 | 证据位置 |
|---|---|---|---|
| **W-1** | UI 三维度缺 ≥2 候选与权衡 | **已完整解决** | `:1713-1727`：布局（卡片/表格/行列表）、交互（`ConfirmDialog`/行内二次确认/`useToast` 5s 撤回）、视觉（`flex-wrap`/`grid` 两行/`overflow-x`）各 3 候选 + 明确排除理由 |
| **W-2** | 删 `--content-max`，改裸值 800px | **部分解决（有 1 处旧文残留）** | `:1747` 已改为 `max-width: 800px` 并删去"不引入新变量"声称；但 **`:1654` 布局 checklist 原文仍残留 `--content-max` 字样**（非阻塞，见 §5） |
| **W-3** | `ConfirmDialog` Escape + 焦点归还/陷阱 | **已完整解决** | `:154`, `:1663`, `:1691-1705`：Escape 改为显式改动归入 `b13`（8 消费点零冲突）；焦点归还/陷阱明示不修并登记为既有缺陷 |
| **W-4** | 元信息对比度 `--c-text-tertiary` 不达 AA | **已完整解决** | `:1750-1761`, `:1768-1769`：元信息改用 `--c-text-secondary`（dark 7.26 / light 5.25 均达 AA），已删矛盾声称 |
| **W-5** | `BaseButton danger` 深色态 2.52:1 | **已完整解决** | `:1756`, `:1782`：撤销改用 `secondary` 变体 + `--c-error` 文字（dark 7.71 / light 5.36），`danger` 2.52:1 登记为既有偏离 |
| **W-6** | DOM 溢出断言修正 + 视口锚定 | **已完整解决** | `:1731-1739`：改 `scrollWidth <= clientWidth` / `el.scrollWidth <= el.clientWidth`、`align-items: flex-start` + `<= 1px`、补重叠断言，并锚定 360 / 393×727（或显式 390×844）/ ≤480 三档关系 |
| **W-7** | §4.3 testid 清单补「作用域」列 | **已完整解决** | `:1308-1333`, `:1797-1801`：加作用域与 E2E 定位式列（`.desktop-only` / `.mobile-only`），并补 `hover: none` 常显断言式 |
| **W-8** | 组件选型 + retry testid + I/O + tab 文案 | **大部分解决** | `:1775-1786` 补齐 `EmptyState`/`TimeDisplay`+`useRelativeTime`/`BaseBadge` 排除/`ConfirmDialog variant="destructive"`；补 `authorized-apps-retry`；定桌面 tab 文案 `"Authorized Apps"`；`:1805` 明确撤销列表 `filter` 更新。小缺口：`listGrants()` 单条 item 键名列表与 `OAuthConsentView` query 参数集未集中成组件 I/O 表（分散在 §4.3/B-1/B-3b） |
| **W-9** | `DESIGN.md` 行号引用修正 | **基本解决（1 处残留）** | `:1549`, `:1304`, `:1333`, `:1735`, `:1780-1785` 均已改对（`:270`, `:271`, `:289`, `:290`, `:201-202`, `:275`, `:237-238`）；仅 **`:1657` 仍残留 `DESIGN.md:263`（应为 `:271`）** |
| **W-10** | 44px 触摸目标 vs `BaseButton` 34/40px 冲突 | **已完整解决** | `:1788-1796`：裁决 `AuthorizedAppsTab.vue` 的 `.revoke-btn` 在 `<=640px` 单点覆盖 `min-height: 44px`（附 6 处全仓先例），不改 `BaseButton` |
| **W-11** | 撤销失败回滚策略 | **已完整解决** | `:1803-1805`：裁决采用悲观更新（`revokingId` in-flight → 成功才本地 `filter` 移除；失败恢复按钮 + 保留行 + error toast + 行内文案） |

> 另确认设计已主动发现并登记 `useToast.ts:17-19` 硬编码 3000ms 自动消失与 `DESIGN.md:178` 的既有偏离（`:1784`），删除了首轮错误声称，改为 toast + 页面内可见错误区双保底，处理诚实且稳妥。

---

## 4. 三维度复评分明细

| 维度 | 子项拆解 | 得分 |
|---|---|---|
| **布局结构** | 组件完整性（三层/双套渲染/三候选+选型齐备，但 `listGrants` item 契约未集中成表、`:118`/`:450`/`:1654` 有旧文残留）+ 移动端考虑（三档视口锚定、堆叠 section、`flex-wrap`、`.desktop-only`/`.mobile-only` testid scoping 明确） | **8/10** |
| **交互行为** | 交互状态覆盖率（列表 6/6 + 确认页 7/7 + `ready` + `data-consent-state`）+ 交互设计细节（无自由输入、悲观回滚、禁用态、三候选权衡）+ 可访问性（`ConfirmDialog` Escape 纳入 `b13` 且 8 消费点零冲突、`--c-accent-secondary` 焦点环、44px 覆盖、既有焦点归还/陷阱诚实划界） | **8/10** |
| **视觉呈现** | 布局一致性 1.5/2（五类度量补至 4 类、`:1654` 残留旧文）+ 颜色与对比度 2.5/3（AA 全实测达标、既有 danger 偏离诚实登记）+ 字体与间距 2.5/3（type scale 与 `--space-*` 锚定具体行、tab 文案明确）+ 组件一致性 1.5/2（`EmptyState`/`TimeDisplay`/`BaseBadge` 排除/`useToast` 偏离对策齐备，`:1657` 残留行号 `:263`） | **8/10** |

---

## 5. 给 P4 / P7 的非阻塞提醒（不打回 P2）

1. **清理三处 r1 旧文残留（P4 实现以 `## UI 设计` `:1543-1812` 为准，P7 一致性检查可核对）**：
   - `P2-design.md:118` M4 表注中的「`/oauth/authorize` 由 AS 端点接管后双 Accept 均 200 JSON」是路由优先序探针的旧句；按 `:1584` 与 `:1370`，`/oauth/authorize` 归 SPA（双 Accept 均返 `200 text/html`），`/api/v1/oauth/consent-context` 才是 AS JSON 端点。
   - `P2-design.md:450` Q8 步骤 1 中的「`GET /oauth/authorize?...` → AS 创建 pending … 通过响应头/页面注入交给前端」为 r1 旧文；按 `:1585` 与 `:1592`，pending 行与 `csrf_token` JSON 字段由 `GET /api/v1/oauth/consent-context` 产生与返回。
   - `P2-design.md:1654` 布局 checklist 仍写 `--content-max`；按 `:1747`，实际使用 `max-width: 800px`（对齐 `SettingsView.vue:140`）。另 `:1657` 引 `DESIGN.md:263` 实为 `:271`（`:1333` 已写对）。
2. **`allow_public_clients` 默认值与 `seed-debug.py` 的协同（`b8` / `b14`）**：
   - `§2 Q10`（`:484`）写 `allow_public_clients` 默认 `false`，而 `B-3b`（`:1614`）让 `seed-debug.py` 预置 `client_id=mcp`（`token_endpoint_auth_method="none"` 的 public client + PKCE）。P4 在 `b8`/`b14` 需明确：**admin 预置的 PKCE public client 是否受该开关限制**，并在 `docs/process/oauth-deployment.md` 写明若需启用时的 `PEEKVIEW_OAUTH__ALLOW_PUBLIC_CLIENTS` 配置值，避免 `make debug-seed` 后走 BDD-44 授权时报 public client 被拒。
3. **`api/oauth.ts` 形状约定（`b8` / `b12` / `b13`）**：
   - `listGrants()` 返回项主键按 `§4.3:1317` 约定使用 `grant_id`（另含 `client_id`、`client_name`、`scopes`、`created_at` ISO UTC 字符串供 `TimeDisplay.vue` 消费）；`OAuthConsentView.vue` 将 `route.query` 的 OAuth 参数（`client_id` / `redirect_uri` / `scope` / `state` / `code_challenge` / `code_challenge_method` / `response_type`）原样透传给 `getConsentContext()`。

---

*P2-review-design.md 结束（plan-design-review / UI 前端设计部分 · 第 2 轮复审）*
