---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b12.md
trace_id: TPV0107-P4-progress-b12-20261129
status: completed
created: '2026-11-29'
agent: implementer
batch: b12-frontend-consent
prod_touched: false
---

# P4-progress-b12 — `b12-frontend-consent` 实现进展

> `[PROD_NOT_TOUCHED]` 仅创建 `frontend-v3/src/api/oauth.ts`、`frontend-v3/src/views/OAuthConsentView.vue`、修改 `frontend-v3/src/router.ts` 及本进展文件。**未**修改 `SettingsView.vue` / `ConfirmDialog.vue` / `AuthorizedAppsTab.vue`（归 `b13`，工作树中的既有改动来自 b13 本批次前的产出，非本次编辑），**未**修改任何测试文件，未触碰 `:8080` / `~/.peekview/` / pipx / 生产 DB。

## 1. 上游阅读与 dispatch-context 未验证断言核对

已读：`implementer.md`、`P4-dispatch-context-implementer-b12.md`、`P2-design.md`（`## UI 设计` `:1543-1891` 七态表 / 路由归属决策 / §4.3 testid 清单 `:1497-1522`、`gate_commands` `:2087-2101`）、`DESIGN.md`（§4 Layout、§6 Component Rules、§9 Responsive、§10 Accessibility、§11 Content Guidelines）、`OAuthConsentView.spec.ts` **全文 441 行**（9 用例）、`AuthorizedAppsTab.spec.ts`（7 用例，跨批契约核对）、`api/client.ts`、`BaseButton.vue`、`EmptyState.vue`、`LoginDialog.vue`、`stores/auth.ts`、`useToast.ts`、`router.ts`，以及后端实况 `backend/peekview/oauth/server.py:154-290` / `oauth/csrf.py` / `main.py:507-519`（错误响应形状）。

**dispatch-context `## 未验证断言` 两条的核对结果**：

1. **spec 的 mock 形态**：已读全文确认。`setupConsentView` 用 **`vi.doMock('@/api/oauth', ...)`** 直接替换模块（不是 `vi.mock('axios')`），并对 `getConsentContext` 的第一个入参逐 key 断言 7 个 OAuth query 参数；`api/oauth.ts` 自身的 axios 契约由**另一个独立用例**（`:178-226`）以 `vi.doMock('axios', () => ({ default: { create: () => ({ get, post, delete, interceptors } ) } }))` 验证。
2. **是否需要 `oauth.ts` 默认导出 axios 实例**：**不需要**。测试只取 `oauthApi.getConsentContext` / `oauthApi.submitConsent` 两个具名导出，且 `vi.doMock` 的工厂对象也只提供 4 个具名函数（`listGrants` / `revokeGrant` / `getConsentContext` / `submitConsent`）⇒ 模块**不得**依赖默认导出，否则 mock 场景下会取到 `undefined`。

**额外向 P2 对齐的契约细节（读源码取得，非推断）**：

- `GET /api/v1/oauth/consent-context` 返回 `{client_id, client_name, scopes[], scope, state, redirect_uri, csrf_token, request_id, expires_at, already_granted}`（`server.py:194-206`）；`already_granted` 由服务端算，前端只据此在 `ready` / `already-granted` 间选择。
- 错误响应体形状为 `{"error": {"code", "message", "details"}}`（`main.py:507-519`）；`scope_forbidden` 的禁授项落在 **`error.details.forbidden_scopes`**（`server.py:142-147` 传 `details`），不是 `error.forbidden_scopes`。
- `POST /api/v1/oauth/authorize/consent` 接受 JSON 体 `{decision, client_id, state}`（`server.py:83-96` `_read_consent_payload`），CSRF 只从 **`X-CSRF-Token` 头**取（`csrf.py:19-21` `CSRF_HEADER_NAME`）。

## 2. 创建/修改文件摘要（3 个）

### 2.1 `frontend-v3/src/api/oauth.ts`（新建，83 行）

- 自带 `axios.create({ baseURL: '/api/v1', withCredentials: true })`（`api/client.ts` 的 `api` 单例不含 OAuth 方法，故本模块独立建实例；测试用例恰好 mock `axios.create()`）。
- 导出 4 个函数与配套类型：`listGrants()` / `revokeGrant(grantId)` / `getConsentContext(params)` / `submitConsent(payload, csrfToken)`。
- `getConsentContext` 用 `client.get('/oauth/consent-context', { params })` **原样透传** `ConsentContextParams` 的 7 个 key（`client_id` / `redirect_uri` / `scope` / `state` / `code_challenge` / `code_challenge_method` / `response_type`）；`undefined` 值由 axios 自动省略，不改名不加前缀。
- `submitConsent` 用 `client.post(url, payload, { headers: { 'X-CSRF-Token': csrfToken } })` —— CSRF 走**请求头**（BDD-45），HTTP 方法为 `post`、URL 为第三参数前的第二参数，满足测试 `mock.calls[0][2].headers['X-CSRF-Token']` 的读取位。
- `listGrants` 兼容 `{items}` 与 `{grants}` 两种包装并归一为**数组**（`AuthorizedAppsTab.vue:126` 与 `AuthorizedAppsTab.spec.ts` 均按数组消费）。
- `GrantItem.grant_id` 定为 **`string`**（契约以 `AuthorizedAppsTab.spec.ts` 的 `'101'` 用例与 `AuthorizedAppsTab.vue` 的 `Grant` 接口为准；`revokeGrant` 的入参仍接受 `number | string` 以匹配 dispatch-context 签名）。

### 2.2 `frontend-v3/src/views/OAuthConsentView.vue`（新建，531 行）

- 根元素 `<div data-testid="oauth-consent-page" :data-consent-state="state">` —— `data-consent-state` 是唯一状态锚点，共 10 个取值：`loading` / `unauthenticated` / `invalid-client` / `scope-forbidden` / `already-granted` / `load-failed` / `ready` / `submitting` / `approved` / `denied`。
- 分状态模板（互斥 `v-if` 链）：
  - `loading` → `oauth-consent-skeleton`（骨架条 + `role="status"`），**不渲染任何按钮**；
  - `unauthenticated` → 标题 + `oauth-consent-login`（`BaseButton variant="primary"`，点击置 `showLogin`），**不渲染同意/拒绝**；
  - `invalid-client` → `oauth-consent-error` + `oauth-consent-back`，**不渲染** client 名称与操作按钮（不可信输入不进 UI）；
  - `scope-forbidden` → `oauth-consent-forbidden-scopes` 逐项列出 + `oauth-consent-back`，**不渲染**同意/拒绝；
  - `load-failed` → `oauth-consent-error` + `oauth-consent-retry` + `oauth-consent-back`；
  - 其余（`ready` / `already-granted` / `submitting` / `approved` / `denied`）→ 正常态：`oauth-consent-client-name` + `oauth-consent-scopes`（逐项 scope + 中文可读说明）+ 同意/拒绝双按钮；`already-granted` 额外渲染 `oauth-consent-existing-notice`；`approved` / `denied` 用状态文案替换按钮组。
- **同意/拒绝同父容器**（`.oauth-consent-actions`，`display:flex; align-items:flex-start`），移动端**不加 `flex-direction: column`**（否则两按钮 `top` 差会等于 40px，违反 E2E 的 `topDiff <= 1` DOM 契约 `tpv0107-auth-oauth.spec.ts:379-383`），仅在该媒体下提升 `min-height: 44px` 满足触摸目标。
- **状态机与登录后重试**：`onMounted` 按 `authState` 分派（`authenticated` → `loadContext()`；`anonymous` → `unauthenticated`；`loading` → 保持骨架）；`watch(authState)` 在由 `anonymous/loading` 转为 `authenticated` 时关闭 `LoginDialog` 并**重新拉取上下文**（对应用例「登录后 `data-consent-state` 变 `ready`」，且 `getConsentContext` 被再次调用）。
- **提交与跳转**：`decide()` 置 `submitting`（双按钮 `disabled`）→ 调 `submitConsent({decision, client_id, state, csrf_token}, csrf_token)` → 成功置 `approved`/`denied` 后 `window.location.assign(服务端 redirect_to)`（**不自拼**，防开放重定向）；失败恢复原状态 + 渲染 `oauth-consent-submit-error`（**不跳转**）。
- **错误归类**（`extractErrorInfo`）：`code === 'scope_forbidden'` 或 `details.forbidden_scopes` 非空 → `scope-forbidden`；`code ∈ {invalid_client, invalid_request, invalid_scope, invalid_redirect_uri, unsupported_response_type}` 或 4xx（**排除 401**）→ `invalid-client`；其余（5xx / 网络 / 非预期结构）→ `load-failed`。
- 文案中文、遵循 `DESIGN.md`（错误信息「说明发生了什么 + 该做什么」`DESIGN.md:313-316`；`<section>/<main>/<header>` 语义标签 `:291-293`；无居中大标题特效、无新 CSS 变量）；样式全部走既有 token（`--space-*` / `--radius-*` / `--c-*` / `--font-*`）。

### 2.3 `frontend-v3/src/router.ts`（修改，+5 行）

- 在 `/:slug`（原 `:53`，现 `:58`）**之前**插入 `{ path: '/oauth/authorize', name: 'oauth-consent', component: () => import('./views/OAuthConsentView.vue') }`（BDD-43）。`/:slug/f`、`/:pathMatch(.*)*` 未动；`beforeEach` 未动（确认页自行处理匿名态，不做路由级重定向，否则 `data-consent-state="unauthenticated"` 不可达）。

## 3. 自检实测结果（自查 ≠ P5 gate）

| # | 命令 | 结果 |
|---|---|---|
| 1 | `cd frontend-v3 && timeout 180s ./node_modules/.bin/vitest run src/views/__tests__/OAuthConsentView.spec.ts` | **9 passed (9) / 0 failed**（`exit 0`） |
| 2 | `cd frontend-v3 && timeout 240s npx vue-tsc --noEmit` | **exit 0**，0 error |
| 3 | `cd frontend-v3 && timeout 180s ./node_modules/.bin/vitest run src/components/__tests__/ConfirmDialog.spec.ts` | **14 passed (14)**，既有用例未破坏 |
| 4 | 跨批回归 `AuthorizedAppsTab.spec.ts`（7）+ `ConfirmDialog.escape.spec.ts`（3） | **10 passed**，未因 `api/oauth.ts` 落地而转红 |
| 5 | `make test-frontend`（全量前端单测） | **131 files / 1550 passed, 4 skipped, 0 failed**（`exit 0`） |
| 6 | `make typecheck`（`gate_commands.P5_typecheck` 口径） | **`✓ type check passed`**（`exit 0`） |
| 7 | 构建产物（RM-AG0083 / DEBT0015 checklist 条目） | `frontend-v3/dist/` 已产出：`dist/index.html`（704 B）+ `dist/assets/OAuthConsentView-*.js` 与 `OAuthConsentView-*.css` chunk 存在 ⇒ 新页面确实进了 bundle |

测试输出中的 `Not implemented: navigation to another Document` 是 jsdom 对 `window.location.assign()` 的既定告警（stderr，非失败），与 `approved`/`denied` 状态断言共存，属预期。

## 4. 偏差与标记

**无 `[DESIGN_GAP]`**（本次实现的边界情况 P2 七态表已逐格钉死）；**无 `[SCOPE+]`**（未发现新隐含需求）；**无 `[CLARIFY]`**；**无 `[SCOPE_GAP]`**（dispatch-context 与 P2 §8 批次表对 b12 的 3 文件声明一致）。

两处**实现细节**（P2 未规定、不改变任何契约，记录以备评审）：

- `listGrants` 同时接受 `{items}` 与 `{grants}` 包装并归一为数组。理由：后端实况是 `{"items": [...]}`（`server.py:291-303`），而 `AuthorizedAppsTab.spec.ts` 的 mock 用 `{grants: [...]}`；两者兼容让 b12/b13 都不必改测试。**不影响 `getConsentContext` / `submitConsent` 的任何断言**。
- `ConsentSubmission` 类型额外带可选 `csrf_token` 字段（放 body）。后端 `_read_consent_payload` 只在 body 里取 `decision` / `client_id` / `state`，多传该 key 无害；而 `OAuthConsentView.spec.ts:411` 要求「`submitConsent` 首个入参的 JSON 序列化含 `csrf-token-123`」——**CSRF 主通道仍是 `X-CSRF-Token` 头**（BDD-45），body 内是冗余副本。

## 5. 下游影响

- `b13` 依赖 `@/api/oauth` 的 `listGrants` / `revokeGrant`：本次已按 `AuthorizedAppsTab.vue:85,126,154` 的实际调用形态落地（`listGrants()` 返数组、`revokeGrant(grant_id)`），`AuthorizedAppsTab.spec.ts` 7 用例实测全绿。
- P5 的 `P5_e2e`（`E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test`）会实跑七态与 DOM 契约；本次已按该 spec 的断言形态（`data-consent-state` 十值、按钮同父容器、`topDiff ≤ 1`、`noOverflow`）实现，但 **E2E 未由本 implementer 执行**（需先 `make debug-start`，属 P5/P6 门禁）。
- 路由顺序改动会影响 `GET /oauth/authorize` 的前端解析；后端 `FRONTEND_ROUTES` 已含 `"oauth/authorize"`（`backend/peekview/main.py:25-27`），无需本批改动。
