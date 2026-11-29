---
phase: P3
generated_by: 主 Agent
task_id: TPV0107
role: test-designer
---

<dispatch_guide>
> ⚠️ 以下派发指引是本次任务的强制指令。执行优先级：派发指引 > 客观查证信息 > 阶段卡片（参考规范）

### 目标

作为 P3 **后端域** `test-designer`，编写**纯红灯 TDD 测试套件**（`backend/tests/test_tpv0107_*.py` 共 8 个文件，对应 `P2-design.md` 的 `dispatch_plan` `b1–b10` 与 `P2-review.md` §4 交接清单第 1–5 项的后端部分），并产出 `P3-test-cases-backend.md`（供组长汇总到唯一 `P3-test-cases.md`）。

**你只写 `backend/tests/test_tpv0107_*.py` 与 `P3-test-cases-backend.md`** —— 不得修改任何生产代码，不得修改既有用例，不得写前端或 MCP 测试。

### 必读文件

- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P1-requirements.md`（45 条 BDD，特别是 `[BASELINE_CHANGE]` 后表四的 team×有效JWT write=404 / delete=404）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-design.md`（`§2` Q1–Q16、`<AUTHZ-SPEC>` `:615-799`、`§6` 实现完成的标志 #1–#20、`§8` 批次清单）
- `{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P2-review.md`（**必读 §4 交接清单 1–8 项**，尤其是 Z1/Z2/Z3/Z4/N10/R11 红灯要点）
- `{project_root}/backend/tests/conftest.py` & `factories.py`（测试隔离机制）

### 8 个目标测试文件与覆盖范围（对齐 `dispatch_plan`）

| 文件路径 | 对应批 | 核心覆盖 BDD / 交接要点 |
|---|---|---|
| `backend/tests/test_tpv0107_credential.py` | b1 | BDD-6/7/8/9/10/13/14/15/38；4 类凭证 `classify()` 判别不降级、cookie 分支拒绝非法/外来 token、`at_` token 签名/exp/aud/iss 校验 |
| `backend/tests/test_tpv0107_grant_protocol.py` | b2 | BDD-4/5/11/12/29/31；`scopes` 9 态归一表（`API_KEY` NULL=全权 / `""`=∅ / OAuth None+∅ 均拒）、`EntryShare` adapter(`{"read"}`)、58×6 风险对照表文档存在性（`docs/architecture/authz-model.md`） |
| `backend/tests/test_tpv0107_access_decision.py` | b3–b6/b9/b10 | BDD-2/3/28/30/32/39/43；`decide() -> Decision(allow, failed_layer, reason)`、`layer_status`（L3→401 / L2→403 / L4→404/403/422）、`UserPermission` 9 行、`ResourcePolicy` 5 类 `kind` + `action` 分档 + `team_owner`、archived 规则、Z1 16+3 禁授端点全 scope OAuth token 均 403（`SESSION_JWT`/`API_KEY` 仍正常）、Z2/Z4 `Container` 四分支（非成员传他人 `team_id`→422、未知 `team_id` 不折叠为 `None`→422、个人 `None`→201、匿名+team→422、`allow_anonymous_create=False`→401、缺 write scope→403）、N10 非 owner 成员 `GET /teams/{slug}`=200、R11 admin+`?share=` 非成员 team=404、`create_entry` slug 保留字派生守卫（含 monkeypatch `FRONTEND_ROUTES`）、`allow_local` 首部早退保留不改 |
| `backend/tests/test_tpv0107_fitness.py` | b3 | 架构适应度：`auth.py` 零 `oauth|grant|authorization_server`、`resource_policy.py` 零 `is_admin`、`security/` 零 `expired` 枚举、唯一 `UserPermission(credential, scope_action)` / `decide()` / `classify()` 定义、`FRONTEND_ROUTES` 含 `settings` 与 `oauth/authorize` |
| `backend/tests/test_tpv0107_oauth_as.py` | b7 | BDD-23/24/25/26/27；AS 三表无外键约束（`PRAGMA foreign_key_list`=[]，删 user 后 AS 行留存）、PKCE S256、authlib Starlette 适配层、授权码与 refresh 轮换 |
| `backend/tests/test_tpv0107_oauth_lifecycle.py` | b8 | BDD-20/21/22/24；OAuth token 撤销即时生效 + 差分表（无「拒绝→放行」残留）、admin OAuth client 3 端点（非 admin 403、幂等 201/200、OAuth 关闭时 `openapi` 仍 58 项）、测量脚本 `scripts/measure-revocation-latency.py` |
| `backend/tests/test_tpv0107_csrf.py` | b8 | BDD-42/45；`GET /api/v1/oauth/consent-context` 返回 `csrf_token`、`POST /api/v1/oauth/authorize/consent` 缺 `X-CSRF-Token` 或跨站 `Origin` 均 403 且不产生 Grant（非仅 SameSite 防线） |
| `backend/tests/test_tpv0107_wellknown.py` | b8/b10 | BDD-16/17/18/19/43；`.well-known/*` 在设/未设 `PEEKVIEW_SERVER__API_KEY` × 3 种 `Accept` 下均可达且按协议返回（不进 Entry slug 查询）；路由索引 `< serve_spa_catchall`；`/settings` 与 `/oauth/authorize` 双 `Accept` 返回 `200 text/html` |

### ⚠️ 极端关键的红灯写作机制约束（违反会导致 `check-tdd-red.py` exit 1）

主 Agent 已审查 `check-tdd-red.py` 源码：`gate_commands.P3` 是 `make test-quick`（无 `P3_formatter`），当测试输出出现 `Traceback` / `SyntaxError` / `ImportError` / `ModuleNotFoundError` 字符串且 `exit_code == 1` 时，`check-tdd-red.py` 会判为 **A-class error（exit 1 阻塞）**，而不是 B 类红灯（exit 0）！
因此，针对尚未实现的模块（`peekview.security.*`、`peekview.oauth.*`）和函数：
1. **绝对禁止在测试文件顶层 `import` 尚未创建的模块**（如 `from peekview.security.access_decision import decide`）。
2. 在需要引用未创建模块/符号的测试函数内部，必须写一个辅助加载器，例如：
   ```python
   import importlib.util
   def _require_attr(module_path: str, attr: str):
       spec = importlib.util.find_spec(module_path)
       assert spec is not None, f"missing module: {module_path}"
       mod = importlib.import_module(module_path)
       assert hasattr(mod, attr), f"missing symbol: {module_path}.{attr}"
       return getattr(mod, attr)
   ```
   **注意**：用 `importlib.util.find_spec(module_path)` 先判 `spec is not None`，这样在模块不存在时直接触发纯粹的 `AssertionError: missing module: ...`，**不会抛出 `ModuleNotFoundError`/`ImportError` 字符串**，且 `--tb=short` 下也不会出现 `Traceback` 字符串！
3. 针对已有 HTTP 路由的端点测试，直接用 `TestClient` 发真实请求并断言预期状态码/响应体（触发纯粹的 `AssertionError`）。
4. **平台假设扫描约束（`check-platform-assumptions.py` 必须 0 命中）**：
   - **禁止**在代码和注释中写任何系统临时目录字面量（如 `/tmp` 字面量——连注释里都不行！需要用 `tmp_path` fixture）；
   - **禁止**裸 `python3` 字面量（用 `sys.executable`）；
   - **禁止**硬编码 `PATH`；
   - **禁止** `subprocess.run(..., text=True)` 不带 `encoding="utf-8"`。
5. **创建型测试清理钩子（强制）**：若测试在非 `tmp_path`（本项测试全部走 pytest `tmp_path` 隔离 `conftest.py`，无需碰真 DB）外创建资源，须 `try/finally` 无条件清理（200/204/404 均视为已清理）。
6. 严禁修改 `backend/tests/` 下既有用例（保证既有 1223 passed 零扰动），只**新建**上述 8 个 `test_tpv0107_*.py` 文件！

### 自检（完成后必须亲自跑）

1. 跑新 8 个测试文件：`cd backend && timeout 180s .venv/bin/python -m pytest tests/test_tpv0107_*.py --tb=short -q` —— **全部收集成功（0 collection error），全为 `FAILED`（红灯），0 `ERROR`，且输出中不含 `ModuleNotFoundError` / `ImportError` / `Traceback` 字样**。
2. 跑平台假设检查：`python3 /home/kity/.agate/v0.83.4/agate/scripts/check-platform-assumptions.py backend/tests`（或针对新建 8 文件）→ **0 命中**。
3. 跑 `check-frontmatter.py` 校验 `P3-test-cases-backend.md` → exit 0。

### 产出

- 8 个新建后端测试文件：`backend/tests/test_tpv0107_*.py`
- 后端测试用例清单：`{AGATE_WORKSPACE}/tasks/TPV0107-unified-auth-mcp-authorization/P3-test-cases-backend.md`（带 frontmatter，列出每条测试函数名 ↔ `BDD-NN` 映射）
- 过程记录：`P3-progress-backend.md`（带 frontmatter）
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

- `peekview=0.28.0`，后端基线 `make test-quick` = **1223 passed, 3 skipped, 0 failed**
- 隔离机制：`backend/tests/conftest.py` `isolate_config_file` 自动隔离 DB/Data 到 `tmp_path`；如需额外测试用户注册，设 `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`（已知坑）
- `P2-design.md` 最终指纹：`0fbef1cbf7918508518cc4d1fcbfdd84`（2026 行）

## 未验证断言

1. **`test_tpv0107_fitness.py` 在实现前是否部分已 PASS**：当前 `auth.py` 确实零 `oauth`，但 `resource_policy.py` 等文件尚不存在，请确保每个文件中至少有一条断言真实红灯（如通过 `find_spec` 检查待建模块或待改逻辑，不出现空绿文件）。
2. **`backend/tests/` 全目录跑 `check-platform-assumptions.py` 是否含历史存量命中**：主 Agent 未对既有 70+ 测试文件全量跑该脚本——你自检时重点确认你新建的 8 个 `test_tpv0107_*.py` 为 **0 命中**。
</objective_info>
