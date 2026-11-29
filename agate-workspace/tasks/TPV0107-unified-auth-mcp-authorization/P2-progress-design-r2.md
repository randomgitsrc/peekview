---
phase: P2
task_id: TPV0107
type: progress
parent: P2-design.md
trace_id: TPV0107-P2-progress-design-r2-20261129
status: done
created: '2026-11-29'
agent: plan-design-review
---

# P2-progress-design-r2 — plan-design-review 第二轮复审（TPV0107）

`[PROD_NOT_TOUCHED]` 本轮复审仅做文件直读、grep/源码核对与只读指纹/frontmatter 校验，未启动服务、未执行任何写库操作、未触碰 `:8080` / `~/.peekview/` / pipx。

## 0. 评审对象指纹核实

| 项 | 启动前期待 | 本轮实测 | 结论 |
|---|---|---|---|
| `P2-design.md` md5 | `24d62c969e23f9a713aacf75c6ad9b46` | `24d62c969e23f9a713aacf75c6ad9b46` | 逐字节一致 |
| 行数 / 字节 | 1947 行 / 215896 B | 1947 行 / 215896 B | 一致 |
| mtime | 2026-11-29 09:47:00 | 2026-11-29 09:47:00.133 | 一致 |

## 1. 读入与核对清单

1. 角色定义：`/home/kity/.agate/v0.83.4/agate/assets/review-roles/plan-design-review.md`（58 行）
2. 派发上下文：`P2-dispatch-context-plan-design-review-r2.md`（450 行，含 3 条未验证断言）
3. 项目约定：`DESIGN.md`（337 行）、`AGENTS.md`
4. 上轮评审：`P2-review-design.md`（md5 `aacb42be…`，rejected，布局 6 / 交互 3 / 视觉 5，4 阻塞 + 11 WARNING）
5. 本轮修订对象：`P2-design.md`（重点通读 frontmatter、§1.1 M4、§1.2/§1.3、§2 Q8/Q10、§4.2–§4.3、§6 #13–#18、§7.4、§8、`## UI 设计` `:1543-1812`）与 `P2-progress.md`
6. P1 需求基线：`P1-requirements.md` §3.11–§3.13（BDD-40–45）
7. 源码逐项复核：
   - `frontend-v3/src/components/ConfirmDialog.vue`（135 行）+ 全仓 `grep` 8 个消费点（`VisibilityMenu.vue` / `EntryDetailDialogs.vue` / `ApiKeySettingsTab.vue` / `UserManagerTab.vue` / `TeamsView.vue` / `StarManageView.vue` / `EntryListView.vue` / `ApiKeyListView.vue`）
   - `frontend-v3/src/views/SettingsView.vue`（192 行）
   - `frontend-v3/src/router.ts`（124 行）
   - `backend/peekview/main.py`（`:425-646`）
   - `scripts/seed-debug.py`（`:150-304`）
   - `frontend-v3/src/styles/variables.css`（168 行）+ `frontend-v3/src/components/BaseButton.vue`（`:70-139`）

## 2. 派发上下文「未验证断言」实核

| # | 未验证断言 | 核实方法 | 结论 |
|---|---|---|---|
| 1 | `## UI 设计` `:1543-1812` 是否已补齐 11 条 WARNING（含多候选权衡、行号修正） | 逐行通读 `:1543-1812` + `grep DESIGN\.md` 全文 23 处引用 | **主干全补齐，3 处旧文/小行号残留（非阻塞）**：`:1654` 仍残留 `--content-max` 原文（与 `:1747` `max-width: 800px` 不一致）；`:1657` 仍引 `DESIGN.md:263`（实际 hover-only 在 `:271`，`:1333` 已写对）；`:118`（M4 表格注）与 `:450`（Q8 步骤 1）残留 r1 旧表述，已被 `:1578-1605` 权威路由决策节覆盖 |
| 2 | `ConfirmDialog.vue` 8 个消费点是否有冲突的 `keydown` 绑定 | 全仓 `grep -rn "ConfirmDialog\|keydown\|escape" frontend-v3/src --include=*.vue` + 直读 `VisibilityMenu.vue` `:200-251` 与 `EntryDetailDialogs.vue` | **零冲突**：7 个消费点无 `Escape` / 全局 `keydown` 监听（`ApiKeySettingsTab`/`ApiKeyListView` 仅输入框 `@keydown.enter`；`EntryListView` 仅 tablist/search；`UserManagerTab`/`EntryDetailDialogs`/`StarManageView`/`TeamsView` 无 keydown）；`VisibilityMenu.vue:244` 的全局 `keydown` 监听以 `if (!isOpen.value) return` 守卫，打开 ConfirmDialog 前 `:201` 已置 `isOpen.value = false`，互不干扰 |
| 3 | 候选 A 下 `/oauth/authorize` 在双 Accept 下与 SPA 协同是否无死锁/循环重定向 | 对照 `router.ts:102-122`、`main.py:435-444, 563-630`、`P2-design.md:1578-1605, 1677-1689` | **无死锁、无循环重定向**：`router.beforeEach` 仅拦截 `/`, `/publish`, `/settings`, `/stars`, `/teams`，不拦 `/oauth/authorize`；匿名用户访问 `/oauth/authorize` 直接挂载 `OAuthConsentView` 并进入 `unauthenticated` 状态唤起 `LoginDialog`，登录成功后就地拉取 `/api/v1/oauth/consent-context`（走 `main.py:435-444` 挂载的 AS router，不与 `/oauth/authorize` 重叠） |

## 3. 四条阻塞项核实结果（全部已解决）

- **B-1（`/oauth/authorize` 路由归属）**：**已解决**。候选 A（SPA 壳 + `/api/v1/oauth/consent-context` JSON + `POST /api/v1/oauth/authorize/consent`）完整自洽；`csrf_token` 载体为 JSON body + `X-CSRF-Token` header；`getConsentContext()` 与 `GET /oauth/authorize` 分工明确；`FRONTEND_ROUTES` 精确列出 6 项。附注 `:118` 与 `:450` 两处 r1 残留语句已由 `§UI 设计` 权威决策覆盖，登记为 P4 参照一致性提醒（非阻塞）。
- **B-2（`/settings` 登记 `FRONTEND_ROUTES`）**：**已解决**。`settings` 与 `oauth/authorize` 均入 `FRONTEND_ROUTES`；slug 碰撞风险已实测评估；§7.4 C4/C5 派生保留字守卫（`frozenset(FRONTEND_ROUTES) | {"api", "users", "health"}`）只作用于自定义 slug，不误伤随机 slug 与既有测试。
- **B-3a（授权确认页七态 + `ConfirmDialog` Escape）**：**已解决**。7×4 状态表完整覆盖未登录 / client 无效 / scope 超权 / 已授权过 / 加载中 / 加载失败 / 提交中及成功去向，配唯一根锚点 `data-consent-state` 与完整 `data-testid`；`ConfirmDialog.vue` Escape 错误已更正并明确纳入 `b13`（`@keydown.escape="cancel"` + `tabindex="-1"`），8 个消费点已扫描确认零冲突，焦点归还与焦点陷阱明确不修以防范围蔓延。
- **B-3b（BDD-44 seed 口径）**：**已解决**。`seed-debug.py` 走 `POST /api/v1/admin/oauth/clients`（`b8` 交付，`require_admin` 幂等创建 `client_id=mcp`）+ `oauth-deployment.md` 提供 PKCE authorize URL + 浏览器登录 `alice` 完成一次授权 → `/settings?tab=authorized-apps` 可见且可撤销；`client_registration` 三态与 `dispatch_plan` 批次（`b8`/`b12b`/`b13`/`b14`）同步更新，链路无循环依赖。

## 4. 11 条 WARNING 核实与三维度新评分

- 11 条 WARNING：**9 条已完整解决**（W-1/W-3/W-4/W-5/W-6/W-7/W-10/W-11 + `useToast` 偏离登记），**3 条基本/部分解决带极小残留**（W-2 `:1654` 残留 `--content-max`、W-8 `listGrants` item 字段与 query 列表分散在上下文未单列 I/O 表、W-9 `:1657` 残留 `DESIGN.md:263` 应为 `:271`），均不构成阻塞。
- 新评分：**布局结构 8/10**（原 6） / **交互行为 8/10**（原 3） / **视觉呈现 8/10**（原 5），全部达到或超过 7 分基线。
- 最终结论：**`status: approved`**（0 阻塞）。
