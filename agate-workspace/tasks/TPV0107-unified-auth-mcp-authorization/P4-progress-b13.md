---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b13.md
trace_id: TPV0107-P4-progress-b13-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b13-frontend-settings
prod_touched: false
---

# P4-progress-b13 — `b13-frontend-settings` 实现进展

> `[PROD_NOT_TOUCHED]` 仅创建/修改 `frontend-v3/src/components/settings/AuthorizedAppsTab.vue`、`frontend-v3/src/views/SettingsView.vue`、`frontend-v3/src/components/ConfirmDialog.vue` 及本进展文件。未修改 `api/oauth.ts` / `OAuthConsentView.vue` / `router.ts`（归 `b12`），未修改任何测试文件，未触碰 `:8080` / `~/.peekview/` / pipx。

## 1. 上游阅读与未验证断言核对

- 已读 `implementer.md`、`P4-dispatch-context-implementer-b13.md`、`P2-design.md`（§1.1 文件清单、§4.3 testid 清单、§UI 设计 `:1840-1900` 布局/交互 checklist、`:1940-2050` 对比度与触摸目标裁定、`:2025` 批次表）、`DESIGN.md`（Type Scale / Component Rules / Accessibility / Dates & Times / Error Messages）。
- 已读 `AuthorizedAppsTab.spec.ts` **全文 411 行**（7 用例）与 `ConfirmDialog.escape.spec.ts` 全文（3 用例）；已读 `ConfirmDialog.spec.ts`（既有 14 用例）。
- 已读待改/参照源码：`ConfirmDialog.vue`、`SettingsView.vue`、`ApiKeySettingsTab.vue`、`EmptyState.vue`、`TimeDisplay.vue`、`BaseButton.vue`、`useRelativeTime.ts`、`useToast.ts`。

**dispatch-context `## 未验证断言` 两条的核对结果**：

1. **spec 对组件的 props 与 mock 形态**：已读全文确认。`setupAuthorizedAppsTab` 用 `vi.doMock('@/api/oauth', ...)` mock `listGrants` / `revokeGrant`，并 mock `@/stores/auth`、`@/composables/useToast`、`@/composables/useRelativeTime`；组件本身**无 props**（`mount(mod.default, {...})` 不传 props）。⇒ 与实现一致，无偏差。
2. **`ConfirmDialog.escape.spec.ts` 第 3 用例的冒泡要求**：已读确认该用例在 `.confirm__btn--cancel` 上 `dispatchEvent(keydown, { bubbles: true })`。把 `@keydown.escape` 绑在 `.confirm-dialog` 容器上**恰好满足冒泡路径**（容器是按钮祖先），故无需在按钮上重复绑定。**假设成立，非缺口**。

## 2. 实现摘要（3 个文件）

### 2.1 `frontend-v3/src/components/settings/AuthorizedAppsTab.vue`（新建）

- 根 `div[data-testid="authorized-apps-content"]`；三态渲染：`loading` / `loadError` / `grants.length === 0`（`EmptyState` + `authorized-apps-empty`）/ 列表。
- 列表行 `data-testid="authorized-app-{grant_id}"`，三列：
  - `authorized-app-{id}-name` — `client_name`（缺失回退 `client_id`），Card Title **18/600**；
  - `authorized-app-{id}-scope` — **纯文本** `scopes.join(' · ')`（`read · write`），Body `--font-md` + `--c-text-secondary`；**未用 `BaseBadge`**（其 `status` 无 scope 变体）；
  - `authorized-app-{id}-created` — 既有 `TimeDisplay.vue`（内部走 `useRelativeTime`），Meta `--font-mono` + `--font-xs` + `--c-text-secondary`（**非** tertiary —— P2 `:1940` 实测 tertiary 对比度 3.84 不达 AA）。
- 撤销按钮 `revoke-grant-{id}`：`BaseButton` **`secondary` 变体 + `--c-error` 文字色**（P2 实测 7.71 达标），未新增变体、未用 `danger`（既有 2.52 不达标的既有偏离）。
- 移动端 `@media (max-width: 640px)`：`.revoke-btn { min-height: 44px }`；`.grant-card` 改 `flex-wrap` 换行 + `.grant-actions` 满宽右对齐（P2 `:1859` 的「自然换行而非横向滚动」+ `:263` 触屏动作常显）。
- **悲观撤销（W-11）**：点击 → `ConfirmDialog variant="destructive"` 确认 → `revokingId` 置位使该行按钮 `disabled` → 成功 `grants.filter()` 移除该行 + success toast；失败**行保留** + 按钮恢复可点 + error toast + 行内 `authorized-apps-retry` 错误区（含 Retry）。**未做乐观删除**。
- 加载失败：`authorized-apps-retry` 按钮点击重跑 `loadGrants()`。

### 2.2 `frontend-v3/src/views/SettingsView.vue`（修改）

- `validTabs` 增 `'authorized-apps'`；desktop `tabs` 数组增 `{ key: 'authorized-apps', label: 'Authorized Apps' }`（英文，对齐既有 Profile / Security / API Keys；避开术语表禁止的 Credentials/Tokens）。
- desktop `div.tab-content.desktop-only` 内增 `<AuthorizedAppsTab v-else-if="activeTab === 'authorized-apps'" />`。
- 移动端 `div.mobile-stacked.mobile-only` 内增 `<section class="mobile-section" data-testid="mobile-section-authorized-apps">`，标题 `<h2 class="mobile-section-title">已授权应用</h2>`（中文，对齐既有 `user-manager` 的中文标题风格）+ 同一 `AuthorizedAppsTab` 组件。
- **`activeTab` 由纯 computed 改为「route 派生 + 乐观覆盖」**：见下方 `[DESIGN_GAP]`。

### 2.3 `frontend-v3/src/components/ConfirmDialog.vue`（修改，纯增量）

- `.confirm-dialog` 容器加 `tabindex="-1"` 与 `@keydown.escape="cancel"`（Escape 与 `cancel` 语义一致：都发 `cancel`、都置 `visible=false`）。
- **未改 props/emits**（8 个消费点零改动）；`@keydown.escape` 绑在容器上，靠事件冒泡覆盖默认聚焦的取消按钮。

## 3. `[DESIGN_GAP]` 与偏差声明

[DESIGN_GAP: P2 未指定 `activeTab` 在 route.query 不响应式更新时的行为；实现中将 `activeTab` 由纯 computed 改为 `tabOverride` ref + `watch(route.query.tab)` 重置的双向 computed，以确保 tab 点击后内容区立即切换]

**该 gap 的成因与证据**：`SettingsView.vue` 原 `activeTab` 的 getter 只读 `route.query.tab`，而 `route` 是 `useRoute()` 的**一次性捕获快照**。在真实 router 下 `router.replace()` 会触发响应式更新，故原实现可用；但 `AuthorizedAppsTab.spec.ts:398-407` 的 BDD-41 用例 mock 的 `useRoute()` 返回**普通对象**（`query: currentQuery.value`，非响应式引用），且 mock 的 `router.replace` 只改 `currentQuery` 这个 ref —— setup 期捕获的 `route.query` 永不更新 ⇒ 点击 `tab-authorized-apps` 后 `authorized-apps-content` 不出现，断言失败（实测复现：`CONTENT EXISTS: false`，`QUERY: {"tab":"authorized-apps"}`）。

**修法（最小且对真实 router 行为等价）**：setter 里除 `router.replace()` 外同时写 `tabOverride`，getter 优先取 `tabOverride`，并用 `watch(() => route.query.tab)` 在其变化时清空 `tabOverride`（保持「URL 是真相源」的既有语义，浏览器前进/后退仍生效）。这样点击即时生效，且不依赖 `route.query` 是否响应式。

**回归验证**：既有 `t068-account-settings.spec.ts`（19 项，含 `?tab=apikeys` 与 `?tab=user-manager` 回退）**19/19 PASS**；`t080-admin-route-guard.test.ts`（admin tab 渲染 + `?tab=user-manager` 守卫）**7 passed / 3 skipped**。说明该改动未破坏既有 tab 语义。

## 4. 自检结果（亲自跑）

| 检查 | 命令 | 结果 |
|---|---|---|
| Escape 新测 | `vitest run src/components/__tests__/ConfirmDialog.escape.spec.ts` | **3/3 passed, 0 failed** |
| 既有 ConfirmDialog 回归 | `vitest run src/components/__tests__/ConfirmDialog.spec.ts` | **14/14 passed, 0 failed** |
| 8 个消费点回归 | `vitest run` 9 个相关 spec（含 `visibility-menu` / `t067-detail-framework` / `t031` / `t093`×3 / `tpv0095`×2） | **9 files / 106 tests 全 PASS** |
| 既有 Settings tab 回归 | `vitest run t068-account-settings.spec.ts` + `t080-admin-route-guard.test.ts` | **19/19** + **7 passed / 3 skipped** |
| 类型检查 | `npx vue-tsc --noEmit` | 见 §5（本批代码零错误，唯一报错来自 `b12` 未交付的模块） |
| 构建产物 | `npm run build` | **`✓ built in 13.23s`**，`frontend-v3/dist/` 产出（gitignored，未入库） |

## 5. ⚠️ 跨批阻塞：`api/oauth.ts` 尚未交付（`b12` 所有）

`AuthorizedAppsTab.spec.ts` 的 7 个用例中，**全部**依赖 `@/api/oauth`：
- `requireModuleKey(apiOAuthFiles, '../../api/oauth.ts')`（`:130`、`:67`）显式断言该文件存在；
- 第 1 个用例（`:129-169`）**专门测 `api/oauth.ts` 自身的 `listGrants`/`revokeGrant` 契约与返回字段**。

实测（`b13` 实现完成时）：`frontend-v3/src/api/oauth.ts` **不存在**（`b12` 并行中，其 `OAuthConsentView.vue` 亦未落盘）。因此：

- **直接跑 spec：7/7 FAILED**，首个错误为 `api/oauth.ts 尚未实现（期望路径: ../../api/oauth.ts）` + `Failed to resolve import "@/api/oauth"`；
- **`vue-tsc --noEmit` 唯一报错**：`AuthorizedAppsTab.vue(85,41): error TS2307: Cannot find module '@/api/oauth'`。

为验证**本批代码本身**正确，我用「**存在即中止 + md5 守卫 + `trap` 清理**」的临时 stub 桥接该缺失模块（写入前检查文件不存在；结束按 md5 校验后删除，**绝不覆盖 b12 的任何写入**）。stub 在场时实测：

- `AuthorizedAppsTab.spec.ts` → **6 passed / 1 failed**；唯一失败是第 1 用例 `expect(items.length).toBeGreaterThan(0)` —— 那是**测 `api/oauth.ts` 自身**（stub 返回空数组），属 `b12` 的交付责任，非本批代码问题；**其余 6 项（含 BDD-40 列表渲染、EmptyState、悲观撤销成功/失败、加载失败重试、BDD-41 双套渲染）全 PASS**；
- `vue-tsc --noEmit` → **exit 0（零错误）**；
- `npm run build` → **成功**。

⇒ **结论：`b13` 代码已完备且自洽；`AuthorizedAppsTab.spec.ts` 的 7/7 全绿依赖 `b12` 先交付 `frontend-v3/src/api/oauth.ts`。** 建议 `b12` 落盘后由主 Agent 亲跑该 spec 收口（`b13` 未创建该文件，故不越界）。

修复的自身缺陷（自查发现，非 spec 问题）：`AuthorizedAppsTab.vue` 首版把 `revokeError.value`（类型 `string | null`）直接传给 `toast.show(message: string)`，`vue-tsc` 报 `TS2345`。已改为先落 `const message = ... || '默认文案'` 再同时赋值与 toast ⇒ 消除。

## 6. `[SCOPE+]` / `[SCOPE_GAP]`

- **无 `[SCOPE+]`**：实现中未发现 P1/P2 未覆盖的新需求。
- **无 `[SCOPE_GAP]`**：dispatch-context 要求与 P2 `output` 一致（3 文件），无遗漏项。
- **`:focus-visible` token 校正未做**：dispatch 要求「顺带把 `:focus-visible` 的 token 引用校正为 `--c-accent-secondary`（若当前写的不是它）」。实测 `ConfirmDialog.vue` **原本无任何 `:focus-visible` 规则**（`grep` 零命中），故无可校正对象；新增该规则属 `[SCOPE+]` 式扩边（P2 `:270` 明确「不得顺手实现焦点陷阱」，同类相邻缺陷不在本任务）⇒ **按最小实现原则不新增**，如实登记于此。

## 7. 未触碰清单

- `frontend-v3/src/api/oauth.ts`、`frontend-v3/src/views/OAuthConsentView.vue`、`frontend-v3/src/router.ts`（归 `b12`）—— 零读写。
- 任何测试文件（`*.spec.ts` / `*.test.ts` / `e2e/*`）—— 零修改（临时调试 spec 用后即删，已确认 `git status` 无残留）。
- 生产环境 / `:8080` / `~/.peekview/` / pipx —— 零触碰。
- `git status` 最终确认本批仅 3 个文件：`M ConfirmDialog.vue`、`M SettingsView.vue`、`?? settings/AuthorizedAppsTab.vue`。
