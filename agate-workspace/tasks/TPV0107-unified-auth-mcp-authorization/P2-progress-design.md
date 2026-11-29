---
phase: P2
task_id: TPV0107
type: progress
parent: P1-requirements.md
trace_id: TPV0107-P2-progress-20261129
status: done
created: 2026-11-29
agent: plan-design-review
---


---

## plan-design-review（P2 设计评审 · UI/前端部分）— 2026-11-29

**评审对象指纹**：`P2-design.md` md5 `aacb42be2e95983b0b9383e15b73a480` / 93576 B / 869 行 / mtime 2026-11-29 06:40:12（= 主 Agent 声明的定稿版，已复核一致）。评审范围：`## UI 设计` 节（:715-789）+ §1.1 M4 前端改动点 + §4.3 testid 清单 + 前端相关影响面；工程侧（Q1–Q16、D1/D4/8.3、gate_commands）不重复评审（另有 plan-eng-review 并行）。

### 结论：rejected（3 阻塞 + 11 WARNING）

| 维度组 | 得分 | 最低分项 |
|---|---|---|
| 布局结构 | 6/10 | 无候选权衡；`scrollWidth<=390` 与 Pixel 5 实际 393 冲突；双套渲染 testid 未声明 scoping |
| 交互行为 | 3/10 | 授权确认页 7 态仅覆盖 1–2 态；`ConfirmDialog Escape 关闭` 属不实断言 |
| 视觉呈现 | 5/10 | `--content-max` token 不存在；`--c-text-tertiary` 元信息与 `BaseButton danger` 深色态实测不达 AA |

### 阻塞问题（3）

1. **`/oauth/authorize` 路径双主人**：§1.1 M4 把它登记进 `FRONTEND_ROUTES`（要 SPA 页面），§2 Q8 又让 `GET /oauth/authorize?...` 由 AS 创建 pending 行并注入 csrf_token（要后端端点）。同一路径只能有一个主人；且若 SPA 壳接管，cshell 拿不到 csrf token —— 设计方案未定义 token 传递通道。BDD-42/45 在此处不可实现。
2. **BDD-43 的「已授权应用页」判据当前必红**：`FRONTEND_ROUTES` 仅含 `{"", "explore", "settings/apikeys", "login"}`，`settings` 未登记。本轮实测 `GET /settings` + `Accept: application/json` → `404 {"code":"NOT_FOUND","message":"Entry not found: settings"}`。M4 只加了 `oauth/authorize`，未加 `settings`，BDD-43 对设置页那一半必然 FAIL。
3. **授权确认页状态测绘缺口 + client 来源未定义**：设计的确认页只有「client-name + scopes + 两个按钮」静态结构。未覆盖：未登录（`router.beforeEach` 无 `/oauth/authorize` 守卫）、client 无效、scope 超出用户权限、已授权过、加载失败、拒绝后去向。且 `PEEKVIEW_OAUTH__CLIENT_REGISTRATION` 默认 `disabled`、无静态 client 供给路径（全仓 grep `预置 client|static client|CLI.*client` 零命中）⇒ 文档化 seed 步骤产不出 client ⇒ BDD-44 的「按文档 seed 后有内容」不可执行。

### 11 WARNING（详见 P2-review-design.md）

W-1 三维度均无 ≥2 候选+权衡（§1.4 三候选是架构级：决策集中度/AS 归属，不是 UI 布局/交互/视觉）；W-2 `--content-max` 在 `variables.css` 不存在（仅 SettingsView 用裸 `max-width: 800px`）；W-3 `ConfirmDialog.vue` 无 Escape 处理器（仅 `LoginDialog.vue:10` 有 `@keydown.escape`）⇒ 「Escape 关闭」不实；W-4 `--c-text-tertiary` 深/浅底实测 3.84:1 / 3.04:1 不达 AA（元信息 12px）；W-5 `BaseButton danger` 深色态白字/`#ff7b72` = 2.52:1 不达 AA（撤销按钮继承此缺陷）；W-6 `scrollWidth <= 390` 与 Playwright `Pixel 5` = 393×727 冲突，应改 `scrollWidth <= clientWidth`（TPV0104 spec 已用此式）；W-7 `authorized-apps-content` 在 desktop/mobile 双套 DOM 各存在一次 ⇒ 未声明 `.desktop-only`/`.mobile-only` scoping（admin.spec.ts:82-83 有既有范式）；W-8 组件清单漏 `EmptyState`（项目空态标准件，`ApiKeySettingsTab` 在用）、`TimeDisplay`/`useRelativeTime`（授权时间格式，DESIGN.md:309-311 要求相对/绝对分档）、error 态「重试按钮」无 testid；桌面 tab 文案未定义（移动 section 写「已授权应用」）；W-9 DESIGN.md 行号漂移：`:263`→触摸 44px 实为 `:270`、`:281`→对比度实为 `:289`、`:283`→焦点实为 `:290`、`:204`→tabs 实为 `:201-202`/`:275`。

### 有证据的实测（本次亲自跑，非引用）

- SPA 路由探针（`PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR/DB_PATH` 指向独立 tmp，`create_app(data_dir=, db_path=)`，httpx ASGITransport）：`FRONTEND_ROUTES = ['', 'explore', 'login', 'settings/apikeys']`；`/settings` + json → **404 Entry not found: settings**；`/settings` + `*/*` → 200 html；`/settings/apikeys`、`/login` 双 Accept → 200 html；`/oauth/authorize` 未登记 → json = 404 Entry not found。
- 对比度（WCAG 公式本地计算）：`#6a7682`/`#121822`=3.84、`#6a7682`/`#0a0d13`=4.19、`#8c959f`/`#ffffff`=3.04、`#9aa7b4`/`#121822`=7.26、`#656d76`/`#ffffff`=5.25、白字/`#ff7b72`=2.52、白字/`#cf222e`=5.36。
- Playwright 设备视口：`Pixel 5` = 393×727、`Desktop Chrome` = 1280×720（`playwright.config.ts` 双 project）。
- `scripts/seed-debug.py` 与 `scripts/seed-data/`：`grep -nE 'oauth|grant|授权'` 零命中（复核 P1 结论）。
- 源码核对：`ConfirmDialog.vue` 全文件无 `Escape`；`SettingsView.vue:72` `validTabs` 四值；`router.ts:102-122` 守卫只覆盖 `/`、`/publish`、`/settings`、`/stars`、`/teams`。

[PROD_NOT_TOUCHED] 本轮仅读源码 + 独立 tmp 目录隔离实例探针，未触碰 `:8080` / `~/.peekview/` / pipx。
