# TPV0107 编排日志

## 2026-11-29 立项

- [DECISION] 编号选 **TPV0107** 而非复用 TPV0106。依据：`git log --all` 中 TPV0106 只出现在被 revert 的 `444e6078`；`55afa456` 撤销后目录已移除、看板引用为 0、`git diff 16c5aabc` 为空。但本地 `.gate-history.jsonl:88` 仍保留其 `task_created` 事件（哈希链，gitignored）。指令第 1、12 节明确「不得擅自复用或假定某个编号可用」，故按「不复用更安全」处置。
- [DECISION] 阶段结构采用 **S0–S5 工作包**而非 agate 默认 P0–P8 直接映射。理由：指令第 11 节要求"现状确认先于设计"，旧方案（TPV0105）最大的失败正是跳过 S0 直接定架构；S0 作为 P1 的第一个动作，其产出再喂给 P2。
- [DECISION] 不派 subagent。P0 按 agate 协议由主 Agent 亲自写 brief，不设评审。
- [NOTE] 本轮实测修正了 TPV0105 记录中两处绝对化表述（`.well-known` 响应随 Accept 头分裂；静默降级后果窄于旧述）。两处均写进 brief 3.3，并直接改变 C8 的验收写法——若沿用旧表述，C8 会写成"所有端点无效凭证一律报错"，那会破坏匿名访问与防私有资源枚举（404）的既有设计。
- [NOTE] `pv_` 管理员 Key 可删用户已实跑复现（`DELETE /api/v1/admin/users/{id}` → 204）。这是本任务最重的安全事实，进 D5。
- [RISK] 未取得 API Key 撤销生效延迟实测数据（探测脚本在登录步骤因缺少验证步骤中断，未重跑）。已登记 U8，移交 S0 补测，未凭推测写入 brief。

## 2026-11-29 D1/D4 定案

- [DECISION] 用户裁定 D1（AS 逻辑独立、部署内置）与 D4（最小 Scope、粗粒度），连同「三类权限不得混为一谈」原则一并写入 brief 第八节，并把 D2–D3、D5–D12 拆到 8.4。8.5 固化不重开原则与变更三件套。
- [DECISION] 为「逻辑独立、部署内置」补了三条可判定含义（代码边界独立 / 不新增进程端口容器 / 状态设计上可分离）。用户只给了方向，若不钉判据，S1 很可能演变成「独立 service 包 + 独立端口」，那就违反「不得提前引入基础设施」。
- [FINDING] 核实 D1 的依赖侧可行性，结论有几处与「装个成熟库就有 AS」的直觉不同：authlib 1.9.10 的 integrations 里 AS 侧**只有 flask_oauth2 与 django_oauth2，没有 starlette_oauth2**；但其 `rfc6749` 核心 `authorization_server.py` 中 `flask`/`django`/`request.args`/`request.form` 各出现 0 次，且 Flask 集成层仅 165 行。⇒ 协议逻辑可复用，框架适配须自写。这与用户要求的「优先复用成熟库、不自研协议」不冲突，但**工作量不能按零算**，已写进 8.1.1 与 U13，交 S1/D8 计入。
- [NOTE] D5 被 D4 收窄：D4 明确「本次不强制 API Key Scope」，故 D5 不能再提「全面改造 API Key 为 Grant」，只能在「保留现状显式记风险」与「提供可选限权 Key」之间选。已在 8.4 的 D5 行写明该边界，避免 S1 越界。
- [NOTE] D4 的「粒度由 API×工具×风险表推出」与 S0 的输出物是同一件事，顺序不能颠倒。旧方案 TPV0105 直接定 `docs:read`/`docs:write` 时并没有这张表——这次把顺序绑死。
- [NOTE] 未推翻任何用户决策。上述 authlib 事实不构成「推翻 D1」的理由——D1 选的是部署形态，而框架适配自写并不改变「逻辑独立、部署内置」的形态选择。

## 2026-11-29 开工（用户指令：依据 agateon 执行完 TPV0107）

- [DECISION] 用户授权本会话一路推进至完成（approval policy = never ask）。故不再逐阶段停下来等"开工"确认，但**协议硬门禁不跳过**：每阶段 gate 由主 Agent 亲跑，产出文件不得由主 Agent 代写。
- [NOTE] 环境自检 5 项已跑（`docs/process/env-check-protocol.md`）：pytest 9.1.1 / ruff 0.15.18 / vue-tsc 5.9.3 / vitest 1.6.1 / MCP node_modules 就绪 / 版本 0.28.0 与 VERSIONS.json 一致 / 工作树干净 / Chrome CDP :18800 可达。全 PASS。
- [FINDING] 本轮独立复现 P0 的 3.3 / 3.4 两张表与 58 API 计数，**结论全部与 P0 一致**（未发现漂移）。其中 `pv_` 可删用户实跑为 `DELETE /api/v1/admin/users/{id}` → `204` 且 victim `count=0`——即最重的安全事实在当前 HEAD `e776bd3b` 上仍成立。
- [FINDING] 纠正 P0 一处口径：P0 的 A11「MCP 无 stdio」判据是 `grep StdioServerTransport` 零命中。实测 `stdio` 在 `mcp-server/src` 有 4 处命中，但**全部是 `cli/service.ts` 的 `spawn(..., {stdio:'inherit'})` 子进程参数**，与 MCP 传输无关。A11 结论成立，但复核者若只 grep `stdio` 会误判为"有 stdio"。已写入 dispatch-context 供 analyst 采用正确判据。
- [DECISION] 不把 P0 的 U1–U14 当已定事实下发。dispatch-context 的 `<objective_info>` 单列「未验证断言」6 条（is_active 链路、撤销延迟、JWT 吊销、authlib 集成层、E2E 基建、测试基线数值），明确要求 analyst 自行核实或标注，防止把推演当事实传下去（TPV0104 教训）。
- [NEXT] 派发 P1 analyst（`P1-dispatch-context-analyst.md`，卡片已注入）。

## 2026-11-29 P1 analyst 首轮 / requirements-review 打回

- [NOTE] P1 analyst 产出 `P1-requirements.md`（875 行，**44 条 BDD**，risk=high，domains=backend/frontend/mcp/security，phases 全量 P1–P8）。主 Agent 亲验：BDD 标题 `^#### BDD-[0-9]+[a-z]?:` 计数 44、编号 1..44 连续无跳号、无违规格式标题；`check-frontmatter` exit 0；`check-pruning` exit 0；`check-gate P1` exit 1（唯一原因 `P1-review.md` 不存在，符合预期）。
- [FINDING] analyst 独立复核 P0 全部成立，但**更正 3 处**：① `require_admin` 生产消费点 **9** 个（P0 说 10）② MCP token 转发点 **2** 处（`client.ts:39` 业务 + `client.ts:136` validateToken），非"单一转发点" ③ **P0 漏了第 4 类凭证** `EntryShare`（`models.py:370-404`）——它在结构上已是一个 Grant（资源范围 + `expires_at` + `max_views` + `created_by` + `revoked_at` + 有状态校验），实跑「`?share=` 200 → revoke 200 → 再访问 404」。故 A6「无 Grant 类持久化基础」的推论不成立，但 A6 字面（无 OAuth 表）仍成立。
- [FINDING] analyst 补齐 P0 三项未测：U1 disable 后旧 JWT/`pv_`/重登全 401（立即生效）；U8 Key 撤销延迟**首获数据**（立即 401，往返 2.4ms，单实例）；U11 **反向发现**——登出后旧 JWT 仍 200、改密后旧 JWT 仍 200，即现有系统**唯一**能使已签发凭证失效的路径是 disable 用户。这条直接成为 D3 的输入。
- [FINDING] analyst 发现 P0 未记录的同类问题：`can_read_entry` **只有 1 个消费点**（`entry_service.py:441`），L4 实际另有 **8 处散写**。P0 称"L4 分散"的定性成立，但把 `can_read_entry` 当统一判定点是错的。
- [GATE FAIL] `check-gate P1` 首轮 exit 1（`P1-review.md` 不存在）—— 预期行为，非缺陷。
- [DECISION] requirements-review 结论 **needs-revision**（BLOCKER=7 / WARNING=10）。主 Agent **亲自复核 7 条 BLOCKER 全部成立**，未盲信：
  - **BLOCKER-7 已独立实测**：把 review 副本 status 改 approved + agent 正确后 gate 仍 exit 1，唯一原因是 `P1-requirements.md:677`/`:862` 散文里含完整 `[NEED_CONFIRM]` 字面串（gate 全文子串匹配）；仅替换这两处 → gate exit 2。这是**纯机械阻断**，与内容无关，必须同批修。
  - **BLOCKER-5 机制核实**：`check-tdd-red.py` 全文无 `change_type`/`refactor` 分支（P3 端跳过红灯纯靠卡片约定）；`check-gate.py` P6 的 refactor 分支在本任务 level-2 契约 `requires.results: true` 下被结构化判据提前 return **绕过**。⇒ 该字段当前不会卡 gate，但语义错误（本任务新增 `.well-known`/AS/两页面/MCP OAuth，非"仅改内部实现"）且与 §8.2「risk=high 必须走 TDD 红灯」自相矛盾，仍须删除。
  - **BLOCKER-6 核实**：`VERSIONS.json` 键只有 `peekview`/`mcp_server`；`Makefile:373-377` 的 ship 判定只有 `PV_CHANGED`/`MCP_CHANGED` 两条。故 `peekview-backend`/`mcp-server` 两名字确与实际发版单元不符。
  - **BLOCKER-4 核实**：§10 宣称「C1–C32 全部有对应 BDD…无遗漏」，但 C25 只落到 §7 Q8 + "P6 逐条验收"，BDD-42 只断言"拒绝→无 Grant"，**无任何 CSRF 判据** → 声明与实际不符。
- [DECISION] 主 Agent 对 BLOCKER-6 的修法**未采纳评审建议的 `[peekview, mcp_server]`**，改为 `[peekview, mcp_server, frontend-v3, docs]` 并要求 §8.1 写明「独立发版单元仅 peekview/mcp_server 两个，frontend-v3/docs 无独立版本槽」。理由：项目先例 TPV0104 用 `[peekview, frontend-v3, docs]` 通过 P8，且 P7 一致性检查依赖 packages 做跨文件核对——砍到 2 个会削弱 P7 覆盖面。这是**主 Agent 对评审建议的实质性修改**，非照抄。
- [DECISION] 增补 W-1~W-10 中的 6 条进必修（W-2/W-3/W-4/W-5/W-7/W-8/W-10），并额外要求补 §7 Q14（`EntryShare` 若属 Grant 类则 I2「缺省拒绝」与其既有放行行为如何共存）——这是评审 D-c 的下游传导缺口，也闭合了 P0 U14。
- [NOTE] 明确告知 analyst「不得推翻」清单 8 条（BDD-7/8 一字不动、BDD-16/17 分列、BDD-20/21 形态、BDD-30/31/32 反例对照、BDD-5 对 EntryShare 的处理、D1/D4/8.3、`[NO_NEED_CONFIRM]`、layout+三维度+ceremony full+phases 全量），防止修复轮把已验证通过的部分改坏。
- [NEXT] 派发 P1 analyst 修复轮（`P1-dispatch-context-analyst-r2.md`，卡片已注入）。

## 2026-11-29 P1 修复轮完成 / 主 Agent 裁决

- [FINDING] 修复轮 7 BLOCKER + 7 WARNING 全修。主 Agent 亲验门槛：`[NEED_CONFIRM]` = **0**、`[NO_NEED_CONFIRM]` = **2**、BDD = **45**（1..45 连续，异常格式行 0）、`change_type` 已删、`packages` = `[peekview, mcp_server, frontend-v3, docs]`、`check-frontmatter` exit 0、`check-pruning` exit 0。
- [FINDING] 修复轮实测出**两个新事实**（P1 首轮与评审均未记录）：
  1. `PEEKVIEW_SERVER__API_KEY` 已设 → `.well-known/*` 两种 Accept 均 **401**（中间件层拦截，放行面不含 `.well-known`）。主 Agent 用修复轮的探针脚本**独立复跑确认**（`能否到达端点自身: False`）。
  2. **`server.api_key` 为空时，无凭证 / 过期 JWT / 错签名 JWT 的 `DELETE /api/v1/entries/{slug}` 均返 200 且资源真被删**。根因：`api/entries.py:477` `no_server_auth = not config.server.api_key` → `allow_local = no_server_auth and current_user is None` → `entry_service.py:993` `if allow_local: return self.delete_entry_by_api_key(slug)`（**跳过全部 owner 检查**）。
- [FINDING] 主 Agent **独立复现第 2 条并扩大验证面**：隔离环境实跑，匿名 `DELETE` 对**公开 entry 与私有 entry 均返 200，owner 随后重读 404**（资源真被删）；同一环境下匿名 `PATCH` 正确返 404。即**删除是唯一失守的动词**。并核实生产配置 `~/.peekview/config.yaml` 的 `server` 块**只有 `base_url`/`port`，未设 `api_key`** ⇒ 该旁路在生产上**是生效的**。
- [DECISION] **`allow_local` 旁路不纳入 TPV0107 范围**，但要求已在 P1 §1.2 表四 + §7 Q15 如实登记。裁决依据：① 它改变的是「local 模式语义」这一**既有部署行为**，收口属产品/兼容判断，用户已在 §10 明确「不允许为了追求架构完整性无限扩大任务」② 本任务的 S2 目标是建立统一 L4 判定入口，`delete_entry` 的 owner 检查本就在 L4 统一化靶点内，届时会被自然覆盖——但**不承诺**在本次修掉旁路本身 ③ 用户 D1/D4 已划定范围，擅自扩边违反 8.5。**此判断已告知 analyst 保持现状登记即可。**
- [DECISION] **W-1（`is_admin` 计数口径）不派回 analyst，由主 Agent 直接补一句口径声明**。理由：主 Agent 实测 `grep -rho` 词频 = **141**、`grep -rn` 行数 = **103**，两个数字都对，只是口径未说明——属于一句话澄清，派发一轮 subagent 不划算。已在 §4.5 补「行数口径 vs 词频口径 vs 端点口径，三者不可互相加总」。
- [DECISION] 三项偏离**全部接受**：① W-4 未拆 22a/22b —— 主 Agent 读过改写后的 BDD-22，单出口差分形式（只断言"撤销只能收紧、不能放宽"，`生效=拒绝→撤销=放行` 格数必须为 0）比原拆号方案**更精确**，且避免了预测"其他凭证该不该成功"这一 P1 不该拍板的判断。② W-8 手工写 `suggest_resolved` —— 脚本 `set`/`append` 双拒是工具限制，非绕过。③ BLOCKER-5 手工删 `change_type` —— 已在派发单授权为唯一例外，删后 `check-frontmatter` exit 0。
- [VERIFY] 新入库 `scripts/probe-runtime-baseline.py`（28.6 KB）由主 Agent **亲自跑通**：`--data-dir .agate-tmp/probe-verify/data` → **exit 0**，产出 48 格矩阵 + JSON。确认其不是纸面声明（BDD-1 的可复跑性成立）。
- [NEXT] 派发 P1 requirements-review 第 2 轮（复审 45 条 BDD + 7 BLOCKER 修复验证）。
