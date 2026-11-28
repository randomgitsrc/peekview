---
phase: P1
task_id: TPV0107
type: review
parent: P1-requirements.md
trace_id: TPV0107-P1-review-r2-20261129
status: approved
created: '2026-11-29'
agent: requirements-review
reviewed_bdds:
- '1'
- '2'
- '3'
- '4'
- '5'
- '6'
- '7'
- '8'
- '9'
- '10'
- '11'
- '12'
- '13'
- '14'
- '15'
- '16'
- '17'
- '18'
- '19'
- '20'
- '21'
- '22'
- '23'
- '24'
- '25'
- '26'
- '27'
- '28'
- '29'
- '30'
- '31'
- '32'
- '33'
- '34'
- '35'
- '36'
- '37'
- '38'
- '39'
- '40'
- '41'
- '42'
- '43'
- '44'
- '45'
---
# P1-review — TPV0107 统一访问认证与 MCP 授权体系（requirements-review，复审第 2 轮）

> 独立复审。只读完成，未修改 `P1-requirements.md` 及任何被评审文件；无任何写仓操作。
> `[PROD_NOT_TOUCHED]` —— 生产 `:8080` / `~/.peekview/` / pipx 全程未触碰；运行时验证全在
> `.agate-tmp/p1-review-r2/` 下用 `backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 临时
> `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH`。
> 评审对象：`P1-requirements.md`（1011 行，45 条 BDD）。复审基准：首轮 `P1-review.md`（needs-revision，BLOCKER=7 / WARNING=10）。
> 所有结论均我自己跑命令得出，未采信 analyst / 主 Agent 自述。

## 结论

**status: approved** — 7 条 BLOCKER 全部实质修好；7 条指定 WARNING 全部通过；回归检查无退化；新发现 6 条均为 WARNING 级。

**BLOCKER 0 条 / WARNING 10 条**（3 条遗留未被指派修 + 1 条新证据 + 6 条本轮新发现）。

## BLOCKER 逐条验证（7/7 已修好）

| # | 项 | 判定 | 我的实测依据 |
|---|---|---|---|
| 1 | BDD-1 探针可复跑 | **已修好**（含 1 处措辞） | 我实跑 `scripts/probe-runtime-baseline.py` → **exit 0**；JSON 实测 `static_facts` **19 条全 PASS**（各含 expected/actual/verdict）、`api_operation_count=58`、`status_matrix_cells=48`、`revocation_timings` **3 类**（user_disable 401/401、apikey_revoke 200→401、share_revoke 200→404）、`well_known_no_master_key` 8 条 + `well_known_master_key` 4 条（全 401）。运行时项/静态项两类产物均可二值判定，首轮「运行时探针产不出 A1–A13」的缺陷已消。**Given 的「受 git 跟踪」当前不成立**（`git ls-files --error-unmatch` exit 1，状态 `??`）→ WARNING-新1，`git add` 即闭合；路径本身未被 ignore（`git check-ignore` exit 1），与首轮被 `.gitignore:105` 忽略的情形不同 |
| 2 | BDD-2 判定基准 | **已修好** | §1.2 **表四确实 48 格**（3 资源 × 4 凭证态），每格均有数字状态码；我写脚本把 48 格与探针 JSON `status_matrix` **逐格比对 → 0 处不符**；BDD-2 的「48 格（4×3×4）」与表四严格对应；delete 列 9 个非有效凭证格**全部**记 200 并带 `※` 旁路说明（与 objective_info 一致，未只记部分行）；口径歧义已用「矩阵读法」段消解，且明确表三不作为本条基准 |
| 3 | BDD-28 可机械断言 | **已修好** | 判据改为 `PRAGMA foreign_key_list(<as_table>)` 读第 7 列 + 一次实删观测，写死到可执行程度。实测 `entry_shares` 两外键 on_delete 均 **NO ACTION**（现状对照成立，首轮未验证断言 3 闭合）；`entries.owner_id` / `team_members.user_id` 确为 **CASCADE**（「不回溯改既有表」的边界成立）；sqlite3 第 7 列确为 `on_delete`。**尾句有内部张力** → WARNING-新4（外层 PRAGMA 断言完整可判，故不阻断） |
| 4 | C25 / CSRF 落点 | **已修好** | 新增 **BDD-45**，两条判据（拒绝 + 无副作用）且**显式禁止「仅以 SameSite=Lax 算通过」**，要求①显式携带受害者 Cookie 构造 ②除 SameSite 外的服务端校验点且移除/篡改后变成功（反向对照）；§10 C25 行已改指 BDD-45；覆盖结论**算术正确**——我逐项点算「有行为 BDD」列举 = **30 项**，32−30 = **2 项**（C7/C31），与「30 + 2」严格一致；CSRF 现状前提复核仍成立（`csrf\|xsrf` 三处 src 0 命中、`samesite="lax"` 4 处）；BDD-45 与 BDD-42 边界清晰不重复（主动拒绝 vs 跨源攻击 + 反向对照） |
| 5 | `change_type: refactor` | **已修好** | `grep -nE '^change_type:'` **无命中**；§8.1 表格该行已删并改为「字段已删除」说明（写明 P3 走功能任务红灯、P6 走结构化 `results`）；§8.2 P3 行同步补该句 → 首轮「§8.2 与 refactor 自相矛盾」已消；其余 `change_type` 命中仅为这两处说明性文字 |
| 6 | `packages` | **已修好（按主 Agent 裁定）** | `[peekview, mcp_server, frontend-v3, docs]` + §8.1 新增「发版单元说明」。我逐条实测：`pyproject name="peekview"` ✓、`VERSIONS.json` 键 `peekview`/`mcp_server` ✓、mcp `name="@peekview/mcp-server"` ✓、`sync_versions.py SOURCE_SLOTS` 确把 `frontend-v3/package.json` 绑到 `peekview` 键 ✓、`Makefile:373` PV_CHANGED 确含 `frontend-v3/` 且**无 docs 分支** ✓、先例 `TPV0104-*/P1-requirements.md:21-24` = `[peekview, frontend-v3, docs]` ✓。⇒「独立发版单元只有 2 个、P8 只对 `peekview`/`mcp_server` bump」足以防止 P8 误跑 4 个独立发版。主 Agent 未采纳我首轮建议 (a)（收窄为 2 个）而取 (b)+说明，其理由经我核实成立，**按此裁定通过** |
| 7 | 散文 `[NEED_CONFIRM]` | **已修好** | `grep -c "\[NEED_CONFIRM\]"` = **0**；`grep -c "\[NO_NEED_CONFIRM\]"` = **2**（`:48` / `:789`，合法行首声明保留未动）；§6 的声明语义完整（『无任何未决的待人工确认项（NEED_CONFIRM 标记）』句保留了语义但去掉了方括号配方）。**副本实测**：把首轮 review 的 status 改 approved + reviewed_bdds 补到 1..45 后 `check-gate.py P1` → **exit 2**，不再报「不合规的 NEED_CONFIRM 标记格式」 |

## 第二优先：7 条指定 WARNING（7/7 通过）

| W | 判定 | 我的实测 |
|---|---|---|
| W-2 `main.py` 两处 `pv_` 硬编码 | 通过 | `grep -n '"pv_"' backend/peekview/main.py` → 仅 **:345**（`x_api_key.startswith`）与 **:351**（`token.startswith`）；`:343` 确为注释行 |
| W-3 `require_admin` 测试数 | 通过 | `grep -c "require_admin" backend/tests/test_admin_perm.py` = **13**（§4.1 已更正为 13 并注明首轮「8」是错的） |
| W-4 BDD-22 双出口 → 单出口差分 | 通过 | 改为「生效/撤销前后差分表」，穷举四种差分，唯一 **FAIL** = `生效=拒绝 → 撤销=放行`；不再预测「其他凭证该不该成功」；「Grant 专属操作」这一未定义项已删；判据仍是单出口二值判定 |
| W-5 BDD-44 句式与 seed | 通过 | Given 改为「按项目文档执行 seed 流程……**并按同一份文档执行其中记载的授权步骤**」，并登记为 P8 文档交付物；`grep -nE "oauth\|grant\|授权" scripts/seed-debug.py` = **0 命中**（我复跑确认「单跑 seed 得空态」这一事实基础成立）；并写明不取「改 seed 造 grant」的理由（会形成 OAuth 依赖循环） |
| W-7 BDD-32 与 admin 短路冲突预告 | 通过 | BDD-32 末尾加「⚠️ 本条与现状冲突……P2 必须定义 admin 在 I1–I3 中的位置」，§7 新增 **Q16**，§11 一致性声明同步；我核实 `entry_service.py:97` 确为 `if entry.is_public or is_admin: return True` |
| W-8 `suggest_resolved` | 通过 | frontmatter 已含 2 条，文本与 §6 两条 SUGGEST 逐条匹配；**副本 gate 复跑不再出现首轮的「2 个 SUGGEST 项」WARNING** |
| W-10 BDD-16/17/18 配置前提 | 通过 | §3.5 新增公共配置前提块，三条各自写「两种配置下观测」并分别列出两种现状对照。我实跑探针确认：已设 `PEEKVIEW_SERVER__API_KEY` 时 `.well-known/*` 两种 Accept **均 401**、`reachable_at_all=False`；未设时 `*/*`=200 text/html、`application/json`=404 Entry not found —— 与 P1 §1.6 表逐格一致 |

## 第三优先：回归检查（10 项全通过，无退化）

按 `^#### BDD-(\d+):` 切块、与首轮版本（`.agate-tmp/p1-r2/P1-requirements.md.bak`，875 行 / 44 条，已确认系首轮版）**逐块 diff**：
改动块 = **BDD-1 / 2 / 22 / 28 / 32 / 44**；其余 **38 条逐字未变**。

| 检查项 | 结果 |
|---|---|
| BDD-7 / BDD-8 仍一字未动 | **UNCHANGED**（仍只覆盖 require_auth 路径、仍保留匿名与 404 防枚举，两个 P0 §3.3 陷阱仍被避开） |
| BDD-16 / BDD-17 仍分列 | 分列，两条独立编号、各一组判据 |
| BDD-20 / BDD-21 形态仍为「测量方法 + 实测值 + 环境」 | **UNCHANGED**，未退化为凭空毫秒阈值 |
| BDD-30 / 31 / 32 反例对照保留 | 30/31 **UNCHANGED**；32 仅**追加**现状冲突预告，原 Then 与反例对照未删 |
| BDD-5 对 `EntryShare` 的覆盖判据保留 | **UNCHANGED** |
| D1 / D4 / 8.3 未被改动 | D1：BDD-26/27 UNCHANGED，28 按首轮给出的可测修法改写且保留含义 3；D4：BDD-29 UNCHANGED；8.3：BDD-30/31 UNCHANGED、32 仅加预告；§11 同步更新 |
| `ui_render_shape: layout` + 三维度 | 保留（frontmatter 与 §9.2 均未变） |
| `ceremony: full` + `phases` 全量 P1–P8 | 保留；`pruned` 空，`phases ∪ pruned = {P1..P8}` |
| BDD 编号连续性 1..45 | 连续、无跳号、无重号（`grep -oE` + `uniq -d` 空）；相对顺序未重排；语义变动仅限 1/2/22/28/32/44 六条，各有本轮修订依据 |
| BDD-45 与 BDD-42 语义重复 | 不重复（见 BLOCKER-4 行） |

## 第四优先：新发现实质问题的处理判断

`allow_local` 旁路（`server.api_key` 为空时无凭证 DELETE 任意 entry 返 200 且真删除）——**我同意「不纳入本次范围」**：

- 我独立复现：anon `DELETE /api/v1/entries/d1` → **200**，owner 随后重读 → **404**（确实被删）；源码 `api/entries.py:474-478` `allow_local = no_server_auth and current_user is None`。
- P1 已如实登记三处（§1.2 表四 `※` 注含「必须按旁路解释，不得当作权限判定结果」、BDD-2 的 delete 列口径约束、§7 Q15），**不含糊、不掩盖**。
- 不纳入的理由成立：它改变的是既有 local 部署语义，属产品/兼容判断；统一 L4 判定会自然覆盖 delete 路径；用户 §10 明确不许无限扩大任务。
- **我闭合了 objective_info 的一半「未验证」**：`/etc/systemd/system/peekview.service` **无 `Environment=` / `EnvironmentFile=`**（grep exit 1），`~/.peekview/config.yaml` 的 `server` 块只有 `base_url`/`port`、**无 `api_key`** ⇒ 生产实例几乎必然启用该旁路。两个独立 artifacts 一致，但仍非端到端（未连 `:8080`）。
- 唯一缺口：Q15 是「问题」不是「验收」，无 gate 兜底 → WARNING-新6（要求 P2 评审明确留痕该裁决）。

## BDD 评审（45 条逐条）

覆盖维度标注约定：**数据**＝数据格式/边界/缺失/迁移；**前端**＝UI 状态/交互/响应式/可访问性；**多端**＝API↔客户端契约；**边界**＝空值/极大值/并发/时区/编码；**兼容**＝旧版本/旧数据/降级。
本轮只对 6 条改动块重新逐条验证，其余 39 条标注「首轮 PASS，本轮回归确认未变」。

### §3.1 现状基线（C1/C2/C32）
- **BDD-1: 通过（本轮复查）** —— 运行时项（58 API / `.well-known` 双配置 / 三类撤销时序 / 48 格矩阵）与静态项（A1–A13，19 条断言含 expected/actual/verdict）**分列**，期望值均写在 P1 正文可对照；我实跑 exit 0 且逐项吻合。维度：数据✓ 前端✗ 多端✗ 边界✗ 兼容✗。遗留：Given 的「受 git 跟踪」待 `git add`（WARNING-新1）。
- **BDD-2: 通过（本轮复查）** —— 48 格矩阵实测齐全，我逐格比对 0 差异；「必含子判据」三条（无凭证读公开 200 / 私有 404 / team 404）与探针一致（我另按 Given 字面重跑 team 四路径亦一致）。维度：数据✓ 前端✗ 多端✗ 边界✓ 兼容✓
- **BDD-3: 通过（首轮 PASS，本轮未变）** —— 四层各有且仅有唯一验证位置 + 不出现「权限 = is_admin + scope」式表述。维度：数据✓ 多端✗
- **BDD-4: 通过（未变）** —— 六类实体四问各有唯一答案且互不冲突。维度：数据✓ 多端✓
- **BDD-5: 通过（未变，首轮认定的最重要隐藏需求）** —— share token 五项 Grant 特征齐备且写进覆盖判据。维度：数据✓ 兼容✓
- **BDD-6: 通过（未变）** —— 跨资源拒 + 拒绝响应不泄露 B 是否存在。维度：数据✓ 多端✓ 边界✓

### §3.2–§3.3（C3–C9）
- **BDD-7: 通过（未变 —— 本轮确认一字未动）** —— 只覆盖「无凭证返 401」的 require_auth 路径，三类无效凭证全 401。维度：数据✓ 多端✓ 边界✓ 兼容✓
- **BDD-8: 通过（未变 —— 本轮确认一字未动）** —— 匿名路径状态码相同 + 私有仍 404 非 403。维度：数据✓ 多端✓ 边界✓ 兼容✓
- **BDD-9 / BDD-10: 通过（未变）** —— 4 变体 OAuth Token 不静默降级；判别失败按未认证处理且不 5xx。维度：数据✓ 多端✓ 边界✓

### §3.4（C10–C12）
- **BDD-11 ~ BDD-15: 通过（未变）** —— BDD-11 五步生命周期（创建→用→列表不含明文→撤销→401）、BDD-12 权限边界记录 + 覆盖该边界的自动化测试（含「已知且被接受的风险」记录）、BDD-13 登录四步 200→200→204→401、BDD-14 disable 回归护栏、BDD-15 失效语义缺口记录。逐块 diff 确认这五条正文一字未动（BDD-15 块内的 diff 仅因紧接 §3.5 新增前言块所致）。维度：数据✓ 多端✓（BDD-15 仅数据✓ 兼容✓）

### §3.5（C19）—— 本轮改动区
- **BDD-16: 通过（本轮复查）** —— 两种配置下均要求 2xx + JSON Content-Type + 可解析 + 必备字段；并写明「若只在未设 master key 的实例验收会得到假阳性」。维度：数据✓ 多端✓
- **BDD-17: 通过（本轮复查）** —— 与 16 分列、不得出现 404「Entry not found」、已设 master key 时同样不得 401。维度：数据✓ 多端✓
- **BDD-18: 通过（本轮复查）** —— 未知子路径两 Accept 同语义且不含「Entry not found」；并明确已设 master key 时「相同语义」指两者都 401（消解了「一个 401 一个 404」的歧义）。维度：数据✓ 多端✓ 边界✓
- **BDD-19: 通过（未变）** —— 新路由不被 SPA catch-all 吞；实现位置附注仍属轻量约束（首轮 WARNING-9 项，未阻断）。维度：数据✓ 多端✓

### §3.6（C13/C21/C22/C23）
- **BDD-20 / BDD-21: 通过（未变）** —— 四类撤销立即拒绝（不写毫秒数）／报告四字段齐全即 PASS（数值不设阈值）。维度：数据✓ 多端✓ 边界✓ 兼容✓
- **BDD-22: 通过（本轮复查，W-4 已修）** —— 单出口差分表：三种差分 PASS、`生效=拒绝→撤销=放行` = FAIL 且该格数须为 0；并保留「用该 Grant 自身凭证必须落在第一种差分」这一硬约束。不自洽已消（不再同时要求「其他凭证可成功」与「不得成功」）。维度：数据✓ 多端✓ 边界✓ 兼容✓
- **BDD-23: 通过（未变）** —— aud/iss/scope 超范围/空 scope 四变体全拒，且空 scope 不得当无限 scope（I2 直接判据）。维度：数据✓ 多端✓ 边界✓

### §3.7（C14/C15/D1）—— 本轮改动区（BDD-28）
- **BDD-24 / BDD-25 / BDD-26 / BDD-27: 通过（未变）** —— OAuth 关闭无副作用、启用不引外网、代码边界独立、不新增部署单元。维度：数据✓ 多端✓ 兼容✓
- **BDD-28: 通过（本轮复查）** —— 已改为两条可机械断言（PRAGMA 第 7 列无 CASCADE / 删 users 行后 AS 行仍在）+ 写死判定命令 + 明确探测范围（只约束 AS 三表、不回溯既有表）+ 现状对照（`entry_shares`=NO ACTION，实测吻合）。首轮「无探测范围的全称否定 + Then 是文档结论」两个缺陷均已消。维度：数据✓ 兼容✓
- **BDD-45（§3.13，本轮新增）: 通过** —— 跨源请求被拒 + 不产生 Grant/Token + 禁止仅 SameSite 算通过 + 反向对照要求 + 不绑定实现形式。维度：数据✓ 多端✓ 边界✓ 兼容✓

### §3.8（C16/D4/8.3）
- **BDD-29: 通过（未变）** —— 58+6 行齐全、每类别有操作集合、类别数 ≤ 同质组数、无预设细粒度。维度：数据✓ 多端✓
- **BDD-30 / BDD-31: 通过（未变）** —— 带反例对照（对有权限的 R' 成功 / 用完整范围凭证成功），能区分「并集实现」与「交集实现」、「范围缺失」与「资源不可达」。维度：数据✓ 多端✓ 边界✓
- **BDD-32: 通过（本轮复查，W-7 已修）** —— I3 判据未变（admin + read scope 仍须受资源规则约束），并新增与现状 `entry_service.py:97` admin 短路的冲突预告 + §7 Q16。维度：数据✓ 多端✓

### §3.9–§3.11（C17/C18/C20/C26–C28/C13/P10/P11/A13/A9）
- **BDD-33 ~ BDD-39: 通过（全部未变）** —— MCP 双端判别一致、不原样转发、不绕过权限、端到端实跑、STDIO 非验收项、`pv_` 双载体兼容、四路径双向八格。维度：数据✓ 多端✓ 兼容✓（BDD-37 仅多端✓/兼容✓）
- **BDD-40 / BDD-41: 通过（未变）** —— 交互行为（2 条→撤销 1 条→剩 1 条）+ 布局结构（≥1024px / ≤480px 双视口、无需横向滚动、结果一致）。量化锚点在，无主观词。维度：前端✓ 边界✓
- **BDD-42 / BDD-43: 通过（未变）** —— 拒绝即不产生 Grant/Token、同意则产生；新前端路由两 Accept 均不落 entry slug 分支。维度：数据✓ 前端✓ 多端✓

### §3.12（人工体验强制节）
- **BDD-44: 通过（本轮复查，W-5 已修）** —— Given 已改为「按项目文档执行 seed 流程**并按同一份文档执行其中记载的授权步骤**」，并把该步骤登记为 P8 文档交付物；Then「≥1 条记录（可见应用标识与授权范围文本，非空态）+ 可点击撤销移除」可观测可数。维度：数据✓ 前端✓ 兼容✓。遗留：文内「18 个 entry」实测为 **24** → WARNING-新5

### 跨条一致性专项
- **保护优先级**：BDD-7（需凭证路径可区分）vs BDD-8（匿名路径不变）按端点类型显式分界，无重叠。✓
- **同场景多保护机制**：BDD-9（OAuth Token 不降级）vs BDD-10（判别失败不降级）覆盖不同输面。✓
- **BDD-42 vs BDD-45**：前者是用户主动选择的正常流程，后者是跨源攻击请求 + 反向对照；两者不重叠、不矛盾，共同构成 C25 闭环。✓
- **BDD-20 vs BDD-21 vs BDD-22**：BDD-20 断言「立即拒绝」性质，BDD-21 只要求测量报告四字段（不设阈值），BDD-22 断言差分方向；三条无相反预期。✓
- **BDD-32 vs BDD-30/31**：BDD-32 只约束 L4 不被 L2 短路，与 I1/I2 正交；admin 位置已转 §7 Q16，未在 P1 拍板。✓
- **BDD-2 vs BDD-16/17/18 的配置口径**：一处要求 delete 列两种配置分别记录、三条要求两种配置分别验收，口径统一。✓

## 隐含需求覆盖（五维度）

- **数据维度：覆盖（有 2 处仍空）** —— 覆盖：存量不破坏（BDD-38）、既有四类凭证实体全覆盖（BDD-5）、空值/缺失（BDD-23/31）、迁移与回滚落点已明确到 P8 文档（§10 C31 不再宣称「有 BDD」）。**仍缺**：① 时区（`grep -nE "时区|timezone"` 全文 **0 命中**；既有 `EntryShare.expires_at` 是 `DateTime(timezone=False)`、`share_service` 需手工补 tz，新增 Token 有效期会撞同一雷区）；② 并发（`grep -nE "并发"` = 0 命中；BDD-20 的「同一请求序列内」未覆盖并发撤销/访问竞态）。→ WARNING（首轮 W-6，未在指定必修清单内）
- **前端维度：覆盖** —— BDD-40（交互行为）/ BDD-41（布局结构，双视口 + 无横向滚动）/ BDD-42（拒绝即不授权）/ BDD-44（人工体验）；三维 ∈ `_FRAMEWORK_DIMS`，无主观词（全文仅「自然」1 处且非判据形容词）。**仍缺**：授权确认页的可访问性（键盘可达/焦点管理）无断言 —— 首轮也缺，属新增建议而非回归。
- **多端维度：覆盖** —— BDD-33（两侧判别一致）/ BDD-34（不原样转发）/ BDD-35（不绕过权限）/ BDD-6（跨资源拒）/ BDD-36（端到端实跑）。我核实 MCP 判别确为独立第二套（`server.ts:104` 只认 `pv_`）。
- **边界维度：部分覆盖** —— 空值/缺失✓（BDD-23/31）、极大值✗、并发✗、时区✗、编码✗（slug/`.well-known` 的 URL 编码边界无用例）。
- **兼容维度：覆盖** —— BDD-13（登录不变）/ BDD-14（disable 护栏）/ BDD-24（OAuth 关闭无副作用）/ BDD-38（`pv_` 客户端兼容）/ BDD-8（匿名与防枚举）；降级由 BDD-9/10 覆盖。

## 同类扫描真实性（本轮抽查）

| 抽查 | 结果 |
|---|---|
| W-1 修复质量：`is_admin` 逐文件分布 | **仍不可复算** —— §4.5 声明「本文一律采用行数口径」，但表中 `admin_service.py = 12` 而该文件含 `is_admin` 的行数实测仅 **10**（12 甚至大于文件可能取值集合，任何子集口径都得不到 12）；`api/entries.py` 表 15 实测 19、`entry_service.py` 表 14 实测 19、`files.py` 表 9 实测 8、`shares.py` 表 3 实测 6、`database.py` 表 4 实测 5、`team_service.py` 表 1 实测 2，且表未列 `auth.py 3` / `share_service.py 6` / `api/apikeys.py 1`。总量 **103 行 / 141 次**（两口径均成立）→ WARNING 维持（analyst 已登记为「不在必修清单内」） |
| `can_read_entry` 单消费点 | 成立（`entry_service.py:89` 定义、`:441` 唯一消费 + 测试注释） |
| `require_admin` 9 端点 | 成立（`api/admin.py` 9 处 `Depends(require_admin)`） |
| `.well-known` src 零命中 | 成立 → 本次纯新增 |
| `main.py` 硬编码 `pv_` 两处 | 成立（:345 / :351；:343 为注释） |
| `API_KEY_PREFIX` 命中数 8 | 成立（`grep -rn` = 8） |
| CSRF 现状 | 成立（`csrf\|xsrf` 三处 src 0 命中；`samesite="lax"` 4 处） |

**结论**：同类扫描的**实质结论**（哪一处、几处、清单在哪个文件）全部可独立复现；缺陷仍在**逐条清单精度**（`is_admin` 分布）→ 维持 WARNING，不升级为 BLOCKER。

## 裁剪评审

**无裁剪**（`phases: [P1..P8]`，`pruned` 空；`check-pruning.py .` → exit 0，`0 mismatches`）。逐阶段：P1 不可裁 ✓；P2 不可裁 + backend 域强制 plan-eng-review ✓；P3 保留理由充分且与 `change_type` 删除后一致（走功能任务红灯）✓；P4 不可裁 ✓；P5 三端基线已实测（1226 / 1531 / 278）✓；P6 有用户可见页面 → Playwright 实跑 ✓；P7 `ceremony: full` 硬要求已满足 ✓；P8 有用户可见改动 → CHANGELOG + 版本（仅 2 个发版单元）✓。

## 审声明（风险分级 / 裁剪声明 vs 证据）

**证据面**：暂存区**无 P1 产出**（`git status --porcelain` 显示 `P1-requirements.md` 为 `??` 未跟踪）；本阶段代码改动面 **0**，故按「P1 声明的改动域 vs BDD 覆盖域」做替代核对。

| 声明 | 我的核对 | 判定 |
|---|---|---|
| `risk_level: high` | 涉凭证签发 + 权限判定 + 可能 schema 变更（Q3 决定） | **匹配** |
| `ceremony: full` → `phases` 含 P7 | `phases` 含 P7；`pruned` 空 | **通过** |
| `domains: [backend, frontend, mcp, security]` | backend（BDD-1/2/7-19/23-32）/ frontend（40-44）/ mcp（33-37）/ security（7/9/23/30/31/32 + 45） | **无漏域** |
| `ui_render_shape: layout` + 三维度 | 三维 ∈ `_FRAMEWORK_DIMS`；UX BDD 齐备（40/41/44）；全文无主观词 | **通过** |
| vision 能力条目 | `need: browser-visual-verification`（含 visual），`status: available` | **通过** |
| `phases` P3 保留理由 | 与 `change_type` 删除后一致 | **通过（首轮矛盾已消）** |
| `change_type` | 键已删除，§8.1/§8.2 表述一致 | **通过** |
| `packages` | 4 受影响模块 / 2 独立发版单元，逐条实测吻合 | **通过** |

## WARNING 汇总（10 条）

1. **`is_admin` 逐文件分布仍不可复算**（§4.5）—— 行数口径声明与表格数字不能同时成立（`admin_service.py` 表 12 / 实测 10，且 12 超出可取值集合）；漏列 `auth.py`/`share_service.py`/`api/apikeys.py` 三文件。总量 103（行）/141（次）成立。建议 P2 前用一条命令重算逐文件表。
2. **时区与并发两维仍无可判定断言** —— 全文 `时区|timezone|并发` 均 0 命中；BDD-20 的「同一请求序列内」不覆盖并发竞态。（首轮 W-6 的一部分，未在指定必修清单内。）
3. **BDD-9/23/29/30/31/39 的多变体未拆号** —— 经反向对照后仍可二值判定故不阻断；BDD-22 的说明已给出「拆则标题数变 46、与固定门槛冲突」的不拆理由，建议 P2 前再议。
4. **WARNING-新1：BDD-1 的 Given「受 git 跟踪」当前不成立** —— `git ls-files --error-unmatch scripts/probe-runtime-baseline.py` exit 1，状态 `??`。主 Agent 在 P1 commit 时 `git add` 即闭合（不在 stage 清单内则 P1 验收时 FAIL）。
5. **WARNING-新2：探针脚本在 backend ruff 配置下报 4 处 SIM115** —— `cd backend && .venv/bin/ruff check ../scripts/probe-runtime-baseline.py` → `:193/:220/:226/:243 Use a context manager for opening files`。当前无门禁扫 `scripts/`（`Makefile:193` 只扫 `peekview/ tests/`；CI 无 ruff；agate pre-commit 无 ruff），故不阻断；但若未来把 `scripts/` 纳入 lint 面会红。
6. **WARNING-新3：探针构造的 team entry owner 与 BDD-2 的 Given 不符** —— 探针 :475-498 用 `hdr_other` 建 team、却用 `hdr_owner` 建 team entry ⇒ 实际 owner=A（A 兼 owner+member），而 Given 写「owner=B 且 A 是**非 owner** 成员」。我已按 Given 字面重跑 team 四路径，结果与表四完全相同（none 404/404/404/200、valid 200×4、expired 404/404/404/200、forged 404/404/404/200）⇒ **数值不受影响**，但「可复跑探针」未严格对齐 Given，建议 P2 前让探针按 Given 构造。
7. **WARNING-新4：BDD-28 实删断言的尾句在两分支下互斥** —— `database.py:32` `foreign_keys: ON`；sqlite3 实测 NO ACTION + FK ON 时 `DELETE FROM users` 直接 `IntegrityError: FOREIGN KEY constraint failed`（父子行都还在），此时「删除后 AS 行仍存在」成立但「应用层对后续请求给出明确错误」不成立（用户还在，请求会成功）；若应用改走「显式先删子行」分支（现 `admin_service.delete_user:511-534` 就是先删 entries/api_keys，我实测 admin 删用户 = 204 成功、shares 行随之消失），则 AS 行不会留下。外层 PRAGMA 断言完整可判，故不阻断；P2 须裁决分支并据此改写尾句。
8. **WARNING-新5：BDD-44 写「18 个 entry」，实际 seed 为 24** —— `ls scripts/seed-data/*/meta.json` = 24（`git ls-files` 同为 24），`seed-debug.py:169` 遍历所有含 `meta.json` 的目录、无数量过滤；「18」的来源是 `seed-debug.py:13` 的 stale docstring。不影响 BDD-44 的「≥1 条授权记录」判据（该判据不依赖 entry 数），但建议 P4 顺手更正 docstring 与本处数字。
9. **WARNING-新6：§7 Q15（`allow_local` 旁路）无验收落点** —— Q15 是问题清单项，BDD 集合中无对应判据。按主 Agent「不纳入范围」的裁定这可接受（理由成立），但要求 **P2 评审显式记录该裁决**（否则该安全面可能静默滑过，且它已在 §1.2 表四里出现 9 次）。
10. **BDD-16/17/18 已加配置前提，但 BDD-2 的「两种配置」实测只做了一种** —— 探针 `status_matrix_config` 实测 `server_api_key_set: false`，`allow_local_bypass_active: true`；BDD-2 要求 delete 列在两种配置下分别记录，探针未做「已设 master key」的矩阵 → P6 待补（属执行面，非 P1 文档缺陷）。

## 我确认通过的部分（说清依据，不编造缺陷）

以下经我独立验证确认达标，后续阶段不要推翻：

1. **7 条 BLOCKER 全部实质修好**，其中 BLOCKER-4/5/6/7 是**完全闭合**（无需任何后续动作）；BLOCKER-1/2/3 的判据本身闭合，仅各有 1 处执行面/措辞遗留（已列 WARNING-新1/新3/新4）。
2. **BDD-7 / BDD-8 本轮确认一字未动** —— 仍精准避开 P0 §3.3 的两个陷阱。
3. **BDD-20 / BDD-21 形态未被改动** —— 仍是「测量方法 + 实测值 + 环境」，未退化成凭空毫秒阈值。
4. **BDD-30/31 反例对照完整保留，BDD-32 仅追加预告未删原判据。**
5. **BDD-22 的双出口不自洽已真正消解**（单出口差分 + 唯一 FAIL 形态），且未引入新的未定义术语。
6. **BDD-28 从「无探测范围的全称否定」变成两条可机械断言 + 写死的判定命令 + 明确的探测范围限定。**
7. **BDD-45 的判据强度足够** —— 显式禁止「仅 SameSite 算通过」，并要求「移除/篡改校验后同一请求变成功」的反向对照。
8. **§10 覆盖结论算术正确**（30 项有行为 BDD + 2 项下游落点 = 32），且明确 C7/C31 不得计入 P6 PASS 总数 —— 这是首轮「无遗漏」过度声明的实质修正。
9. **`packages` 的发版单元说明与实测逐条吻合**，P8 不会误跑 4 个独立发版。
10. **`change_type` 删除彻底**，§8.1 表格与 §8.2 P3 行表述一致，首轮自相矛盾已消。
11. **回归检查零退化** —— 除 6 个改动块外，38 条逐字未变；D1/D4/8.3、`ui_render_shape`、`ceremony: full`、`phases` 全量、BDD 编号连续性全部保持。
12. **同类扫描的实质结论仍可独立复现**（`can_read_entry` 单消费点、`require_admin` 9 端点、`.well-known` 零命中、`main.py` 两处硬编码、CSRF 零机制）。

## 证据与复现（全部只读）

| 断言 | 命令 / 证据 |
|---|---|
| 散文 NEED_CONFIRM = 0，合法声明 = 2 | `grep -c "\[NEED_CONFIRM\]"` = 0；`grep -c "\[NO_NEED_CONFIRM\]"` = 2（:48/:789） |
| BDD 45 条且 1..45 连续无重号 | `grep -cE '^#### BDD-[0-9]+[a-z]?:'` = 45；`grep -oE '^#### BDD-[0-9]+' \| sort \| uniq -d` 空 |
| 每条单一 G/W/T | 自写切块脚本：45/45 = (1,1,1) |
| 探针实跑 | `backend/.venv/bin/python scripts/probe-runtime-baseline.py --data-dir .agate-tmp/p1-review-r2/probe/data --json .agate-tmp/p1-review-r2/probe/out.json` → **exit 0** |
| 19 条静态断言全 PASS | JSON `static_facts`：A1,A1b,A2,A3,A4,A5,A6,A7,A7b,A8,A8b,A9,A9b,A10,A10b,A11,A12,A12b,A13 → 全 `verdict: PASS` |
| 表四 48 格逐格一致 | 自写脚本比对 P1 表四 vs JSON `status_matrix` → `cells compared: 48, mismatches: []` |
| `.well-known` 双配置 | JSON `well_known_no_master_key`（8 条：`*/*`=200 text/html、`application/json`=404 EntryNotFound）+ `well_known_master_key`（4 条全 401，`reachable_at_all=False`） |
| 三类撤销时序 | JSON `revocation_timings`：user_disable 401/401；apikey_revoke 200→401（4.0ms/2.2ms）；share_revoke 200→200→404 |
| BDD-2 team 列按 Given 字面重跑 | 隔离实例：owner=B、A 为非 owner 成员 → none 404/404/404/200、valid 200×4、expired 404/404/404/200、forged 404/404/404/200（与表四一致） |
| BDD-28 现状与张力 | `PRAGMA foreign_key_list(entry_shares)` → 两条 `NO ACTION`；`entries`/`team_members` → `CASCADE`；`database.py:32` `foreign_keys: "ON"`；sqlite3 复现 NO ACTION+FK ON → `IntegrityError` |
| `allow_local` 旁路真删 | 隔离实例：anon `DELETE` → 200，owner 重读 → 404；源码 `api/entries.py:474-478` |
| 生产是否设 master key（只读） | `/etc/systemd/system/peekview.service` 无 `Environment=`/`EnvironmentFile=`（grep exit 1）；`~/.peekview/config.yaml` 的 `server` 块只有 `base_url`/`port` |
| 探针未入库 | `git ls-files --error-unmatch scripts/probe-runtime-baseline.py` → exit 1；`git status --porcelain` → `?? scripts/probe-runtime-baseline.py`；`git check-ignore -v` → exit 1（未被忽略） |
| 探针不进 pytest / ruff 门禁 | `pytest tests/ --collect-only` = **1226 tests collected**；`backend/pyproject.toml` `testpaths=["tests"]`；`Makefile:193` ruff 只扫 `peekview/ tests/`；`cd backend && ruff check ../scripts/probe-runtime-baseline.py` → 4 处 SIM115 |
| `can_read_entry` 唯一消费 + admin 短路 | `entry_service.py:89` 定义、`:441` 消费；`:97` `if entry.is_public or is_admin: return True` |
| `main.py` 硬编码两处 | `grep -n '"pv_"'` → :345、:351（:343 注释） |
| `require_admin` 9 端点 / 测试 13 处 | `grep -c "Depends(require_admin)" api/admin.py` = 9；`grep -c "require_admin" backend/tests/test_admin_perm.py` = 13 |
| `is_admin` 双口径 | `grep -rn \| wc -l` = **103**；`grep -rho \| wc -l` = **141**；逐文件见 WARNING-1 |
| CSRF 零机制 | `csrf\|xsrf` 三处 src = 0；`samesite="lax"` 4 处 |
| seed 不产 grant | `grep -nE "oauth\|grant\|授权" scripts/seed-debug.py` = 0 命中 |
| seed entry 实为 24 | `ls scripts/seed-data/*/meta.json \| wc -l` = 24；`git ls-files ... \| grep -c meta.json` = 24；`seed-debug.py:13` docstring 仍写 18 |
| 发版单元 | `VERSIONS.json` = `{peekview:0.28.0, mcp_server:0.12.0}`；`pyproject name="peekview"`；mcp `name="@peekview/mcp-server"`；`sync_versions.py SOURCE_SLOTS` 把 `frontend-v3/package.json` 绑 `peekview` 键；`Makefile:373` PV_CHANGED 无 docs 分支 |
| TPV0104 packages 先例 | `agate-workspace/tasks/TPV0104-*/P1-requirements.md:21-24` = `[peekview, frontend-v3, docs]` |
| frontmatter / 裁剪 / 版本一致性 | `check-frontmatter.py` exit 0；`check-pruning.py .` exit 0（0 mismatches）；`scripts/sync_versions.py --check` exit 0；`scripts/check_doc_consistency.sh` exit 0 |
| gate 副本自检 | 副本 `check-gate.py P1` → **exit 2**（`reviewed_bdds` 补到 1..45 后）；首轮 1..44 在副本上 → exit 1，报「reviewed_bdds 与 P1 BDD 集合不相等」 |
| 工作树状态 | `git status --porcelain`：本任务 P1 产出均 `??`；`scripts/probe-runtime-baseline.py` 为 `??` |

`[PROD_NOT_TOUCHED]` —— 本次复审未运行任何服务、未访问 `:8080`、未读写 `~/.peekview/` 内数据文件、未动 pipx。
只读查看了 `/etc/systemd/system/peekview.service` 与 `~/.peekview/config.yaml`（判断生产是否配置 master key）。
所有运行时验证在 `.agate-tmp/p1-review-r2/` 下的独立子目录（`probe/`、`team4/`、`del2/`、`fk/`、`fkapp2/`、`mk/`、`gatecopy/`）完成，进程均已退出。
