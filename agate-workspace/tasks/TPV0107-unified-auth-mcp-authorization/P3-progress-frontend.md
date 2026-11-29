---
phase: P3
task_id: TPV0107
type: progress
parent: P2-design.md
trace_id: TPV0107-P3-progress-frontend-20261129
status: done
created: '2026-11-29'
agent: test-designer
---

# P3-progress-frontend — 前端域 TDD 测试设计进度

> 环境隔离：`[PROD_NOT_TOUCHED]` —— 全程不触碰 `:8080` / `~/.peekview/` / pipx，不修改任何 `.vue`/`.ts` 生产代码或既有 `ConfirmDialog.spec.ts`。

## [read] 上游输入与既有代码核对完成
- 已读 `test-designer.md`、`P3-dispatch-context-test-designer-frontend.md`、`P1-requirements.md`（§3.11–§3.13 BDD-40–45）、`P2-design.md`（`§4.3`、`§6`、`## UI 设计`）、`P2-review.md`（§4 第 5–8 项）、`AGENTS.md`
- 已读既有前端源码与测试参照：`ConfirmDialog.vue`、`ConfirmDialog.spec.ts`、`SettingsView.vue`、`ApiKeySettingsTab.vue`、`router.ts`、`stores/auth.ts`、`BaseButton.vue`、`EmptyState.vue`、`TimeDisplay.vue`、`useToast.ts`、`t068-account-settings.spec.ts`、`tpv0104-route-state-sync.spec.ts`、`tpv0104-viewer-hardening.spec.ts`、`admin.spec.ts`、`playwright.config.ts`、`tsconfig.json`、`vite-env.d.ts`

## [write] 产出 4 个测试文件与清单文档
- `frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts`（3 用例）
- `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`（7 用例）
- `frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`（9 用例）
- `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`（8 用例 × 2 Playwright projects = 16 项，覆盖 BDD-40–45、双视口、DOM 视觉契约、`.desktop-only`/`.mobile-only` 作用域、`data-consent-state` 七态、截图目录约定与 `afterEach` 无条件清理钩子）
- `agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/P3-test-cases-frontend.md`

## [verify] 自检实跑结果
- Vitest 3 新文件：`3 failed (3), 19 failed (19)` —— 全为清晰 `AssertionError` 红灯
- 既有 `ConfirmDialog.spec.ts`：`1 passed (1), 14 passed (14)` —— 无回归
- `npx playwright test --list e2e/tpv0107-auth-oauth.spec.ts`：`Total: 16 tests in 1 file` —— 语法与清单有效
- `./node_modules/.bin/vue-tsc --noEmit`：exit 0
- `check-frontmatter.py` 校验 `P3-test-cases-frontend.md` 与 `P3-progress-frontend.md`：待最终校验
