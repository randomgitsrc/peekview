---
phase: P3
task_id: TPV0107
type: test-cases
parent: P2-design.md
trace_id: TPV0107-P3-test-designer-frontend-20261129
status: draft
created: '2026-11-29'
agent: test-designer (frontend 批)
batch: frontend
scope: BDD-40~45
---

# P3 测试用例清单 — TPV0107 frontend 域（BDD-40–BDD-45）

> 本文件是 frontend 批的用例清单片段，供主 Agent 与 backend / mcp 批汇总。
> 依据：`P1-requirements.md`（§3.11–§3.13 BDD-40–45）+ `P2-design.md`（`§4.3`、`§6`、`## UI 设计` `:1543-1891`）+ `P2-review.md`（§4 第 5–8 项）。
> 环境隔离：`[PROD_NOT_TOUCHED]` —— 仅产出前端测试代码与本清单，未触碰 `:8080` / `~/.peekview/` / pipx，未修改任何生产 `.vue`/`.ts` 或既有 `ConfirmDialog.spec.ts`。

## 被测对象（尚未实现 → 红灯）

| 待实现（P4 批次） | 说明 |
|---|---|
| `frontend-v3/src/components/ConfirmDialog.vue` `[b13]` | `.confirm-dialog` 增 `@keydown.escape="cancel"` + `tabindex="-1"` |
| `frontend-v3/src/components/settings/AuthorizedAppsTab.vue` `[b13]` | 列表 3 列（`client_name` / `scopes` `read · write` / `TimeDisplay`）+ `.revoke-btn`（移动 `min-height: 44px`）+ `EmptyState` + `authorized-apps-retry` + 悲观撤销回滚 |
| `frontend-v3/src/views/SettingsView.vue` `[b13]` | `validTabs` 增 `'authorized-apps'`；`.desktop-only` tab 与 `.mobile-only` section 双套渲染 |
| `frontend-v3/src/api/oauth.ts` `[b12]` | `listGrants` / `revokeGrant` / `getConsentContext` / `submitConsent`（带 `X-CSRF-Token`） |
| `frontend-v3/src/views/OAuthConsentView.vue` `[b12]` | `data-consent-state` 七态（`unauthenticated` / `invalid-client` / `scope-forbidden` / `already-granted` / `loading` / `load-failed` / `submitting`）+ `ready`/`approved`/`denied`，透传 `route.query` 7 个 OAuth 参数 |
| `frontend-v3/src/router.ts` `[b12]` | `/oauth/authorize` 注册在 `/:slug` 之前 |
| `backend/peekview/main.py` `[b10]` & `scripts/seed-debug.py` `[b14]` | `FRONTEND_ROUTES` 含 `settings` 与 `oauth/authorize`；`seed-debug.py` 预置 `client_id='mcp'` |

## test_code_dir 声明

```yaml
test_code_dir:
  vitest_specs:
    - frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts    # B-3a: ConfirmDialog Escape 键关闭
    - frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts       # BDD-40/41/44 + W-8/W-11 悲观回滚 + SettingsView 集成
    - frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts             # BDD-42/43/45 + B-3a 七态 + W-8 参数透传与 X-CSRF-Token
  e2e_specs:
    - frontend-v3/e2e/tpv0107-auth-oauth.spec.ts                           # BDD-40~45 + 双视口 + DOM 视觉契约 + 强制清理钩子
```

## BDD ↔ 用例映射（BDD-40–BDD-45）

| BDD | 验收条件（P1 / P2） | 测试用例（编号引用 BDD） | 载体 | `data-testid` / 契约锚点 |
|---|---|---|---|---|
| BDD-40 | 已授权应用列表展示 2 条（应用标识/范围/时间），撤销 1 条后变 1 条且原 token 访问被拒；悲观回滚与 `listGrants` 契约 | `AuthorizedAppsTab.spec.ts`（7 cases）+ `tpv0107-auth-oauth.spec.ts::test_bdd_40_authorized_apps_list_and_revoke` | Vitest + E2E | `.desktop-only [data-testid="authorized-apps-content"]` / `authorized-app-{id}` / `-name` / `-scope` / `-created` / `revoke-grant-{id}` / `authorized-apps-empty` / `authorized-apps-retry` |
| BDD-41 | 桌面 1280×800 与移动 390×844 / Pixel 5 393×727 / 360px 均可达且无横向溢出、移动撤销按钮 ≥44px 且常显（`opacity === 1`）、撤销结果一致 | `AuthorizedAppsTab.spec.ts` + `tpv0107-auth-oauth.spec.ts::test_bdd_41_desktop_authorized_apps_reachable_and_no_overflow` & `test_bdd_41_mobile_authorized_apps_reachable_touch_44px_and_revoke` | Vitest + E2E | `.desktop-only [data-testid="tab-authorized-apps"]` / `.mobile-only [data-testid="mobile-section-authorized-apps"]` / `desktop_1280x800.png` / `mobile_390x844.png` |
| BDD-42 | 授权确认页存在，拒绝不产生 Grant / Token，同意产生 Grant / Token；B-3a 七态（`data-consent-state`）与 DOM 视觉契约（对齐/不重叠/不溢出）；`ConfirmDialog` Escape 关闭 | `ConfirmDialog.escape.spec.ts`（3 cases）+ `OAuthConsentView.spec.ts`（7 cases）+ `tpv0107-auth-oauth.spec.ts::test_bdd_42_consent_deny_creates_no_grant_then_approve_creates_grant_and_visual_contract` & `test_bdd_42_consent_seven_states_observable_via_data_consent_state` | Vitest + E2E | `[data-testid="oauth-consent-page"][data-consent-state]` / `oauth-consent-approve` / `oauth-consent-deny` / `oauth-consent-login` / `oauth-consent-error` / `oauth-consent-back` / `oauth-consent-forbidden-scopes` / `oauth-consent-existing-notice` / `oauth-consent-skeleton` / `oauth-consent-retry` / `oauth-consent-submit-error` |
| BDD-43 | `/settings` 与 `/oauth/authorize` 在 `Accept: application/json` 与 `Accept: */*` 下均返回 `200 text/html`（SPA），不进入 entry slug 解析；`router.ts` 中 `/oauth/authorize` 排在 `/:slug` 之前 | `OAuthConsentView.spec.ts` + `tpv0107-auth-oauth.spec.ts::test_bdd_43_spa_routes_dual_accept_return_html_not_entry_slug` | Vitest + E2E | `router.resolve('/oauth/authorize')` + 双 Accept HTTP 断言 |
| BDD-44 | 按文档 `make debug-seed` 预置 `client_id='mcp'` 后完成一次浏览器授权，`/settings?tab=authorized-apps` 呈现非空态记录 | `AuthorizedAppsTab.spec.ts`（空态反向基线）+ `tpv0107-auth-oauth.spec.ts::test_bdd_44_seed_mcp_client_and_authorize_yields_non_empty_settings` | Vitest + E2E | `GET /api/v1/admin/oauth/clients` 含 `mcp` + `.desktop-only [data-testid="authorized-apps-empty"]` 计数 0 |
| BDD-45 | 授权确认端点拒绝缺 `X-CSRF-Token` / 跨源 `Origin` 请求且无 Grant 产生，反向对照（携带合法 `X-CSRF-Token` + 同源 `Origin`）成功创建 Grant | `OAuthConsentView.spec.ts`（`X-CSRF-Token` 头契约）+ `tpv0107-auth-oauth.spec.ts::test_bdd_45_consent_rejects_missing_csrf_and_cross_origin_without_grant` | Vitest + E2E | `POST /api/v1/oauth/authorize/consent` `X-CSRF-Token` + `Origin` 双重校验与无副作用计数 |

## P3 实跑自检结果

1. **Vitest 3 新文件红灯确认**：`3 failed (3) | 19 failed (19)`（全部为清晰 `AssertionError` 红灯，0 syntax / transform / hoisting 错误）。
2. **既有 `ConfirmDialog.spec.ts` 无回归**：`1 passed (1) | 14 passed (14)`。
3. **Playwright E2E 清单与语法校验**：`npx playwright test --list e2e/tpv0107-auth-oauth.spec.ts` → `Total: 16 tests in 1 file`（8 用例 × `chromium` + `Mobile Chrome`），0 语法错误。
4. **`vue-tsc --noEmit` 类型检查**：exit 0（0 errors）。
