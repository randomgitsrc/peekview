---
phase: P3
generated_by: 主 Agent
task_id: TPV0107
role: test-designer
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

作为 P3 **前端域** `test-designer`，编写**红灯 TDD 测试**（Vitest 单元测试 + Playwright E2E 测试），覆盖 `BDD-40`–`BDD-45`、`P2-design.md` `## UI 设计` 节（`:1622-1891`）及 `P2-review.md` §4 交接清单第 5–8 项的前端部分，并产出 `P3-test-cases-frontend.md`。

**你只写前端测试文件与 `P3-test-cases-frontend.md`** —— 不得修改生产代码（`.vue`/`.ts`/`.css`），不得破坏既有 `ConfirmDialog.spec.ts` 用例。

### 必读文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（§3.11–§3.13 的 `BDD-40`–`BDD-45`）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-design.md`（**权威口径以 `## UI 设计` `:1543-1891` 与 `§4.3` `:1308-1334` 为准**，绕行 r1 旧文 `:118`/`:450`）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-review.md`（§4 第 5–8 项交接清单）
- `{project_root}/frontend-v3/src/components/__tests__/ConfirmDialog.spec.ts`
- `{project_root}/frontend-v3/e2e/tpv0104-viewer-hardening.spec.ts` & `frontend-v3/playwright.config.ts`

### 测试文件与覆盖范围

1. **Vitest 单元测试**（新建，不修改既有 `ConfirmDialog.spec.ts`）：
   - `frontend-v3/src/components/__tests__/ConfirmDialog.escape.spec.ts`：测试 `ConfirmDialog` 在 `visible=true` 时按 `Escape` 键发出 `cancel` 事件（`.confirm-dialog` `keydown.escape`）。当前源码无 `keydown.escape` 处理 → **红灯**！
   - `frontend-v3/src/components/__tests__/AuthorizedAppsTab.spec.ts`：测试 `AuthorizedAppsTab.vue` 组件存在性（或挂载渲染）、列表 3 列（`client_name` / `scopes` `read · write` / `TimeDisplay`）、`EmptyState` 空态、悲观撤销回滚（成功移除 / 失败恢复行 + `authorized-apps-retry` 行内错误区，不依赖 3s toast）、移动端 `.revoke-btn` 类存在、`api/oauth.ts::listGrants()` 返回项包含 `{grant_id, client_id, client_name, scopes, created_at}` 契约。
   - `frontend-v3/src/views/__tests__/OAuthConsentView.spec.ts`：测试 `OAuthConsentView.vue`、`data-consent-state` 根属性覆盖七态（`unauthenticated` / `invalid-client` / `scope-forbidden` / `already-granted` / `loading` / `load-failed` / `submitting` + `ready`/`approved`/`denied`）、透传 `route.query` 的 OAuth 7 个参数给 `getConsentContext()`、`X-CSRF-Token` 携带提交同意/拒绝（BDD-42 / BDD-45）。
   - **Vitest 编写红灯规范**：如果目标 `.vue`/`.ts` 尚未创建，直接顶层静态 `import` 会造成 Vite 解析失败（这在 vitest 里也是 fail，但建议优先用 `fs.existsSync` 检查或动态 `await import(...)` 确保报错信息清晰明确，不掩盖逻辑断言）；`vi.mock()` 必须遵守 hoisting 规则（回调只用字符串字面量，禁止引用外部变量）。

2. **Playwright E2E 测试**：
   - `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`（与 `P2-design.md` `gate_commands.P5_e2e` 完全同名！）：
     - 覆盖 `BDD-40`（已授权应用列表展示 2 条、撤销 1 条变 1 条且原 token 访问被拒）、`BDD-41`（桌面 1280×800 `.desktop-only` 与移动 390×844 / 393×727 `.mobile-only` 双视口均可到达且 `scrollWidth <= clientWidth`、`height >= 44`）、`BDD-42`（授权确认页拒绝不产生 Grant / 同意产生 Grant）、`BDD-43`（`/settings` 与 `/oauth/authorize` 双 `Accept` 返回 `200 text/html`）、`BDD-44`（人工体验：按文档 `seed` 预置 `client_id='mcp'` + 走授权后 `/settings?tab=authorized-apps` 非空态）、`BDD-45`（跨站请求无 `X-CSRF-Token` 或非法 `Origin` 拒绝且无 Grant）。
     - **DOM 度量视觉契约**：验证 `scrollWidth <= clientWidth`、按钮 `height >= 44`、同意/拒绝按钮同父容器 `Math.abs(a.top - b.top) <= 1`、`oauth-consent-scopes` 与 `oauth-consent-client-name` 不相交。
     - **双套渲染作用域定位**：严格使用 `.desktop-only [data-testid=...]` 与 `.mobile-only [data-testid=...]`（防止 strict mode 双元素报错）。
     - **双视口截图落盘约定**（供 P6 验收与 vision-analyst）：路径指向 `agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/evidences/`（用 `fileURLToPath` 相对定位，避免 cwd 差异），包含 `desktop_1280x800.png` 与 `mobile_390x844.png`。
     - **创建型测试清理钩子（强制）**：E2E 创建的临时用户/client/grant/entry 必须创建即注册并在 `afterEach` / `afterAll` 无条件清理（接受 200/204/404 为已清理），绝不污染 debug DB。

### 自检（完成后必须亲自跑）

1. Vitest 红灯运行：`cd frontend-v3 && timeout 180s ./node_modules/.bin/vitest run src/components/__tests__/ConfirmDialog.escape.spec.ts src/components/__tests__/AuthorizedAppsTab.spec.ts src/views/__tests__/OAuthConsentView.spec.ts` —— 确认这 3 个新文件全部 **FAIL**（红灯），且既有 Vitest 全量跑过不引入任何既有用例回归：`timeout 180s ./node_modules/.bin/vitest run src/components/__tests__/ConfirmDialog.spec.ts` → PASS。
2. E2E 语法与 TypeScript 类型校验：确认 `frontend-v3/e2e/tpv0107-auth-oauth.spec.ts` 语法合法（`npx playwright test --list e2e/tpv0107-auth-oauth.spec.ts` 可被正确列出，0 syntax error）。
3. `check-frontmatter.py` 校验 `P3-test-cases-frontend.md` → exit 0。

### 产出

- Vitest 新文件：`ConfirmDialog.escape.spec.ts`、`AuthorizedAppsTab.spec.ts`、`OAuthConsentView.spec.ts`
- Playwright E2E：`frontend-v3/e2e/tpv0107-auth-oauth.spec.ts`
- 清单与记录：`P3-test-cases-frontend.md`、`P3-progress-frontend.md`（均带 frontmatter）
</dispatch_guide>

<!-- AGATE_CARD_START -->
## 当前阶段卡片：P3

路径：phase-cards/P3-tdd.md
---
# P3 — TDD 测试设计

> 当前状态：[首次 / 重试 #N / 裁剪跳阶]
> 裁剪跳阶 → 确认 P1 phases 不含 P3 + 有合规理由（risk=low + 跳过风险已声明）→ 跳过，读 P4 卡片

## 如果是首次进入本阶段

0. 跑 `agate-capture-env-baseline.py $TASK_DIR`（自动捕获环境基线）。**必须执行**。
   该步骤不阻塞流程——脚本的 stderr 输出（含 WARNING）均可忽略，执行完直接继续步骤 1。

**创建型测试清理钩子（强制要求）**：测试含创建资源用例（建团队/条目等）时，须声明清理钩子要求——创建即注册、测试结束无条件删除（不因响应非 2xx 中止删除）、删除接受 200/204/404 为已清理（afterEach 清理队列模式）；验收环境残留由清理钩子与 post-test 残留检查共同兜底（见 P6 卡）。

1. 派发 test-designer subagent → 产出 P3-test-cases.md + 测试代码目录
   1.1 写 P3-dispatch-context-test-designer.md（派发指引：目标/约束/上游关联/输入文件 + 客观查证信息）
2. 主 Agent 跑 check-tdd-red.py 确认红灯
3. git add {AGATE_WORKSPACE}/tasks/{Txxx}/（含 .state.yaml + 产出文件，若 .gitignore 忽略需 git add -f）
   ⚠️ 此时 .state.yaml 的 phase 保持 P3，不要提前写 P4——phase = 本 commit 的产出阶段
4. git commit -m "wf({Txxx}-P3): {摘要}"（phase=P3，P3 产出含 P3-test-cases.md + 测试代码）
5. P3 commit 完成后进入 P4：**phase 推进 P4 随 P4 产出 commit 一起**（P4-implementation.md 就绪后），不是单独 phase commit

## refactor 任务：回归测试口径

> 适用：P1 frontmatter 声明 `change_type: refactor` 的任务（P2-design.md §3.4）。功能任务（缺省）走上方既有 TDD 口径，不受本节影响。

refactor 任务无新增功能行为可断言，P3 测试设计改用**回归测试口径**：

- **测试设计 = 回归测试口径**：复用/保留既有测试用例，标注每条回归用例覆盖了重构涉及的哪些文件/路径；**不新增功能行为断言**（无新行为可断言）。
- **跳过 check-tdd-red 红灯步骤**：重构无新功能断言，测试套件本就全绿，红灯语义不适用（check-tdd-red 对 refactor 任务会误报 exit 2 绿灯）。回归质量由 P5 全量回归（gate_commands.P5）+ P6 的 `regression.log`（全量回归重跑）兜底。CI 兜底（`agate-ci-verify.py`）逐提交回放 pre-commit 与 commit-msg hook 判定，不单独执行 TDD 红灯检查。
- **P3 gate 不变**：仍为文件存在性检查——refactor 的 P3 产出是 P3-test-cases.md（回归口径声明 + 既有用例覆盖映射），文件存在即满足 gate。

## 如果是重试

确认上一轮失败原因（测试设计不合理 / 未覆盖关键 BDD / 非真红灯）
→ 读 agate/rules/state-transitions.md 确认 retry 上限（P3 MAX=2）

## 前置条件

- [ ] P2-design.md files_to_read 完整（测试设计需要知道实现导航）
- [ ] P2-review.md status: approved（P2 不可裁剪）

## 派发

- **角色**：test-designer（`{agate_root}/assets/execution-roles/test-designer.md`）
- **输入**：P2-design.md + P1-requirements.md（BDD 验收条件，每条 `#### BDD-NN` 对应一个测试用例）
- **输出**：P3-test-cases.md + test_code_dir/
- **派发 prompt**：`{agate_root}/assets/templates/dispatch-prompt.md`

## 产出规格

- P3-test-cases.md 必须声明 `test_code_dir: {路径}`
- 每条测试用例对应一条 P1 的 `#### BDD-NN` 验收条件（1:1 映射）
- UI 任务（P2 ui_affected: true）：必须含 Playwright/E2E 用例

## gate 规则

**check-gate.py P3**（hook + 主 Agent 预跑，秒级文件检查）：
- exit 1：P3-test-cases.md 不存在
- exit 2：P3-test-cases.md 存在（TDD 红灯由 check-tdd-red.py 独立确认）

**check-tdd-red.py**（主 Agent 手动确认红灯 + CI backstop P3 兜底）：

```bash
check-tdd-red.py $TASK_DIR
```

- **exit 0**：真红灯（assertion 失败 / 项目内 import 失败 = B类错误）— 测试正确但因实现未写而失败
- **exit 1**：假红灯（SyntaxError / 第三方 import 失败 = A类错误）— 测试代码自身错误
- **exit 2**：绿了 — 实现先于测试，违反 TDD
- **exit 3**：无可用测试运行器

**技术栈无关**：check-tdd-red.py 通过 formatter 将测试输出标准化为 JSON，不直接解析任何框架的输出格式。formatter 在 gate_commands.P3_formatter 中声明（可选）。不提供 formatter 时退化为 exit-code-only（所有红灯 = 可推进）。

**探测链**：`$TEST_RUNNER` 环境变量 → `gate_commands.P3`（P2-design.md 声明）→ `which pytest` → exit 3。`$TEST_RUNNER` 始终优先（退化为 exit-code-only，无 formatter）。

**formatter 选择**：见 `assets/formatters/README.md` 速查表。常用：pytest → `pytest.sh`，vitest → `vitest.sh`，go test → `go-test.sh`，其他 → `generic-exit-only.sh`。

## 按包拆分并行（条件触发，非强制）

> 仅当 P2 packages > 1 且包间无依赖时适用。单包任务跳过本节。
> 并行上限 / 失败批 retry / 共享文件统一后处理见 dispatch-protocol「派发编排机制」并行规则。

当 P2 声明多个 packages 且包间无数据依赖时，P3 可拆分并行：

1. 每个 package 派一个 test-designer subagent
2. 各自写各自的测试文件（不同目录）
3. 各自返回路径 + 摘要
4. 主 Agent 汇总后统一 commit

拆分判据（本阶段特定）：
- P2 packages > 1 且包间无数据依赖 → 可并行
- 单包或包间有依赖 → 串行（不拆分）
- P2 未声明 packages → 串行

每个 subagent 的 dispatch-context 必须明确其负责的 package 范围（约束节写"只写 {pkg} 目录下的测试"）。

## 推进条件（全部满足才写 phase: P4）

- [ ] check-tdd-red.py exit 0（真红灯确认）
- [ ] P3-test-cases.md 存在且含 test_code_dir
- [ ] 测试代码目录存在
- [ ] UI 任务：Playwright/E2E 用例存在
- [ ] **新增/改动的测试文件通过平台假设扫描**：`python3 {agate_root}/scripts/check-platform-assumptions.py <测试目录>` → **0 命中**
  - 用 `{agate_root}`（协议根占位符）而非裸 `agate/scripts/`：本卡其余处写 `agate/scripts/...` 是**面向 agateon 自身**的惯例，而本条对**任何使用者项目**都成立（`{agate_root}` 由 `agate-resolve.py` 解析）
  - 扫 R1~R6（裸 `python3` / 硬编码 `PATH` / 系统临时目录字面量 / 其它平台假设 / **`subprocess` 文本模式缺 `encoding=`**）。**注释里的字面量也算命中**——writer 最常踩的就是这个
  - 来历（DEBT0048）：P3 曾只查"红灯对不对"，平台假设要到 **P4 全量 pytest** 才由 `check-platform-assumptions.py` 的 bdd-8（全树 0 命中）抓出 ⇒ 多一个"收口小修"回合。**本仓 2026-09-29 两批修复各自又踩了一次**（新测试注释写系统临时目录字面量）
  - 修法：需要该路径字面量时**运行时拼接**（如 `TMP = "/" + "tmp"`），仓库既有惯例
  - ⚠️ **扫描面限定**：`check-platform-assumptions.py` 只扫 `.bats/.bash/.sh/.py` 四种后缀（源码 `L128`）——**TS/JS 测试文件不在扫描面内**。故本条对 **Python/shell 测试项目**成立；**前端项目（Playwright/vitest 等 .ts/.js 用例）跑该自查恒绿，不等于无平台假设**——那类项目的平台无关性需另想办法（已知缺口，见 DEBT0048 记录）。

## 常见错误

1. **测试绿了才 commit**：测试已在 P4 之前通过 → 违反 TDD"测试先于实现"原则。P3 的 gate 要求红灯
2. **忘记声明 test_code_dir**：后续阶段找不到测试代码 → P5 跑 gate_commands 时找不到测试路径
3. **测试覆盖不全**：只为部分 BDD 写了测试 → P6 验收时那些 BDD 没有自动化验证
4. **gate 不过 ≠ 你失败了**：红灯指向工作/设计的问题，不指向你。正确动作是诊断→退回/重试/PAUSED，不是修改产出让它变绿。
5. **只覆盖交互路径，忽略前置状态**：测试设计应覆盖 BDD Given 隐含的前置状态，不只覆盖 When/Then 路径（详见 WORKFLOW.md §P3 测试设计指导）

## 下游影响

- P4 用测试驱动实现（implementer 看测试理解预期行为）
- P5 跑同一套测试验证实现正确性（gate_commands.P5）

> 完成 → 读 phase-cards/P4-implementation.md
<!-- AGATE_CARD_END -->

<objective_info>
## 环境状态

- 前端 `vue-tsc 5.9.3` / `vitest 1.6.1` 就绪
- `playwright.config.ts` 有两个 project：`Desktop Chrome` 与 `Mobile Chrome`（Pixel 5 `393x727`），无 `webServer`（连 `http://127.0.0.1:8888`）
- `ConfirmDialog.vue` 当前无 `@keydown.escape` 处理（主 Agent 已核实零命中）

## 未验证断言

1. `frontend-v3` 的 `npm run typecheck` 是否扫描 `e2e/` 或仅扫描 `src/`：主 Agent 未查 `tsconfig.json` `include` 范围；因此你在 `src/**/__tests__/*.spec.ts` 中写不存在组件的动态 `import(...)` 时，请确保其语法不导致 `vue-tsc` 在 P3 就报不可忽略类型错（或用 `/* @vite-ignore */` + `import.meta.glob` 检查文件存在性，既能在 Vitest 触发 clean assertion red-light，又不破坏 `vue-tsc`）。
</objective_info>
