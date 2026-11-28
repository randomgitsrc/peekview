---
phase: P1
task_id: TPV0107
type: progress
parent: P0-brief.md
trace_id: TPV0107-P1-progress-20261129
status: done
created: 2026-11-29
agent: requirements-review
---

# P1-progress-review — TPV0107 requirements-review

> 只读角色。生产 `:8080` / `~/.peekview/` / pipx 全程未触碰 → `[PROD_NOT_TOUCHED]`
> 临时目录：`.agate-tmp/p1-review/`（已被 .gitignore:105 忽略）
> 未执行任何写仓操作（无 checkout/restore/reset/stash/clean/add/commit）。

## 1. 输入读取完成

- 角色定义 `assets/review-roles/requirements-review.md`（109 行）✓
- dispatch-context（395 行，含 P1 卡片 + objective_info）✓
- `P1-requirements.md`（875 行）✓ 全文
- `P0-brief.md`（641 行）✓ 全文
- `AGENTS.md` / `agents/project.md` ✓
- `phase-cards/P3-tdd.md` 与 `P6-acceptance.md` 的 refactor 小节 ✓
- `rules/review-mapping.md` ✓

## 2. A 项 — 可二值判定性（独立复核，不采信主 Agent 自述）

| 检查 | 我的实测 | 结论 |
|---|---|---|
| BDD 标题计数 | `grep -cE '^#### BDD-[0-9]+[a-z]?:'` = **44** | 与主 Agent 一致 |
| 编号序列 | `1 2 3 ... 44` 连续、无重复、无跳号 | 通过 |
| 违规格式标题 | 用 `^#+[ ]*BDD-` 反选，`grep -v` 过滤规范行后 **0 命中**（exit 1） | 通过 |
| 每条单一 G/W/T | 自写脚本按 `^#### (BDD-\d+):` 切块，逐块计数 `^- Given` / `^- When` / `^- Then` | **44/44 全为 (1,1,1)，无例外** |
| 中间态措辞 | grep `⚠️ 调整` / `部分通过` → 0 命中 | 通过 |
| 主观词 | grep `可读/美观/流畅/平滑/自然/响应灵敏/友好` → **0 命中** | 通过 |

**A 项结论：通过。**

## 3. B 项 — 三条高危判据（逐条查）

### BDD-7 / BDD-8（C8 口径）— 通过
- BDD-7 Given 明确限定「某端点在无凭证时返回 401 且在有有效凭证时成功」——即**只有 require_auth 路径**；Then 要求三类无效凭证全 401。**未写成"所有端点一律报错"**。
- BDD-8 Given 明确「某端点允许匿名访问」，Then 要求「两者状态码相同」+「私有 entry 对非 owner 仍 404 而非 403」。与 P0 §3.3 修正一致。
- 源码核对：`entry_service.py:89-104` docstring 确有 N8 反枚举说明（我直读确认 "N8 anti-enumeration guard"）；`auth.py:188` 单一 `return None` 确认 A3 成立。
- **判定：BDD-7/8 正确避开了 P0 3.3 警告的陷阱。**

### BDD-16 / BDD-17（`.well-known` 双 Accept）— 通过
- BDD-16 = `Accept: */*` → 2xx + JSON Content-Type；BDD-17 = `Accept: application/json` → 与 BDD-16 完全相同 + 「不得出现 404 且文案为 Entry not found」。
- 两条**分列**，且 BDD-17 带「说明」解释为何必须分列。符合 dispatch 要求。
- 我自己实测确认两者当前响应不同：读 `.agate-tmp/p1-s0/s0-result.json` 的 `well_known` 字段 —— `*/*` → 200 `text/html`，`application/json` → 404 `{"code":"NOT_FOUND","message":"Entry not found: .well-known/..."}`。与 P1 §1.2 表格逐项一致。
- **判定：通过。**

### BDD-20 / BDD-21（C22 量化指标）— 通过
- BDD-20 明确写「**不写具体毫秒数**」，只要求「立即（同一请求序列内）即拒绝」这一二值性质。这是正确形态。
- BDD-21 要求报告含「测量方法（含测量点定义）+ 实测值 + 测量环境（实例数/存储后端）」四字段齐全即 PASS，**数值本身不设阈值**。
- 既没有凭空猜数值，也不是完全没有可测判据。符合 dispatch 描述的「正确形态」。
- **判定：通过。**

## 4. F 项 — 同类扫描真实性抽查（我 grep 验证，不信自述）

### 抽查 1：`can_read_entry` 只有 1 个消费点 — **PASS**
```
$ grep -rn "can_read_entry" --include=*.py .
backend/peekview/services/entry_service.py:89:def can_read_entry(...)   ← 定义
backend/peekview/services/entry_service.py:441:  if not can_read_entry(  ← 唯一消费点
backend/tests/test_team_visibility.py:3: ...                        ← 测试注释
```
完全一致：1 定义 + 1 消费 + 1 测试注释。P1 §4.4 的「只有 1 个消费点」成立。

### 抽查 2：`require_admin` 生产消费点 9 个 — **PASS（P0 的 10 处确为错）**
```
$ grep -n "require_admin" backend/peekview/api/admin.py
7: from ... import require_admin
25,33,44,55,67,80,89,98,110: Depends(require_admin)   ← 9 处
```
`auth.py`: 3 处（定义 :203 + docstring :206/:208）；`test_admin_perm.py`: 13 处。
P1 说的「9 个端点 + 定义 1 + docstring 2 + import 1 + 测试 8」——**测试数为 13 而非 8**（P1 表格写 8 处），属数值小偏差，不影响「集中单文件」判断。**结论成立，附 1 条 WARNING**。

### 抽查 3：`is_admin` 103 处非测试命中 — **PASS（总数对，逐文件分布有 6 处偏差）**
```
$ grep -rho "is_admin" --include=*.py backend/peekview/ | wc -l
103   ← 与 P1 一致
```
但逐文件核对（我自写脚本区分字面行/出现次数）：
| 文件 | P1 声明 | 我实测 | 差 |
|---|---|---|---|
| entry_service.py | 14 | 19 | +5 |
| api/entries.py | 15 | 19 | +4 |
| admin_service.py | 12 | 10 | -2 |
| files.py | 9 | 8 | -1 |
| database.py | 4 | 5 | +1 |
| api/shares.py | 3 | 6 | +3 |
| team_service.py | 1 | 2 | +1 |
| cli.py / api/auth.py / models.py / apikey_service.py | 13/7/2/2 | 同 | 0 |
| **P1 表格未列** | — | `auth.py` 3、`services/share_service.py` 6、`api/apikeys.py` 1 | 漏 3 文件 |

**总量 103 成立；逐行清单不可复算（用"出现次数"或"字面行数"两种口径都不匹配 P1 的分布），且漏列 3 个文件（含 `share_service.py` 6 处）**。这是 F 项的实质缺陷——WARNING 级，见 review。

### 抽查 4（额外）：`.well-known` src 零命中 — **PASS**
`grep -rn "well-known\|well_known" backend/peekview frontend-v3/src packages/mcp-server/src` → **0**。P1 §4.2 "确认零命中" 成立。

### 抽查 5（额外）：`_looks_like_jwt` / `API_KEY_PREFIX` / `_is_global_api_key_auth` — **PASS 且有增益发现**
- `_looks_like_jwt`: 定义 `_shared.py:85`；消费 `auth.py:154`、`_shared.py:112`；import `auth.py:21`；测试 `test_t082_dedup.py:35-39`。P1 说的"5 处"按字面行算成立。
- `API_KEY_PREFIX`: 定义 `models.py:75`；生成 `apikey_service.py:69`；判别 `auth.py:182`、`_shared.py:106/112`；import ×2。P1 说的 7 处成立。
- **P1 指出的 `main.py:343` 硬编码字面量——我实测是 `main.py:345` 与 `main.py:351`（两处！）**，不是 343（343 是注释行）。P1 少算一处硬编码点。这是**增益发现**（WARNING）。
- `_is_global_api_key_auth`: 定义 `_shared.py:90`；消费 `entries.py:109/412/470/543`（4 处）+ `files.py:146/540`（2 处）= 6；import ×2；测试 `test_t082_dedup.py:44-48`。P1 说的 10 处成立。

### 抽查 6（额外）：`get_current_user` 16 个消费点 — **数对，行号有小错**
P1 列 `files.py:191,232,311,669`（Depends 4 处）+ `files.py:473`（直接调用）+ `entries.py` 6 处。我实测正是这 11 个 `use` 行 + 2 def + 2 import + 2 doc + 1 comment = 18 行。**P1 说"非测试 19 处命中中 16 处为实际消费"——我算 18 行命中，`backend/tests` 另有 1 处（`test_t082_di.py:102` docstring）**。数量级正确，小数值偏差。

**F 项结论：抽查 6 条中 4 条完全成立、2 条（`is_admin` 逐文件分布、`main.py` 字面量行号）有可复算性子集缺陷但不动摇结论。判 WARNING，不判 BLOCKER。**

## 5. G 项 — P0 时效性质疑 D-a/D-b/D-c

- **D-a（require_admin 10→9）**：我已独立复算确认 9 个 `Depends(require_admin)`。P0 §3.5「被引用 10 处」与 known_risks 亦写 10。**判定轻微** — 关键判断「消费点集中单文件 `api/admin.py`」不受影响。✓
- **D-b（client.ts 单一转发点→2 处）**：我实测 `client.ts:39`（`request()` 内 `'Authorization': Bearer ${userToken}`）与 `client.ts:136`（`validateToken`）确为 2 处；`client.ts:206 fetchEntryRaw` 确为无凭证公网抓取（headers 只有 `X-PeekView-Source`）。P0 §3.6 写"`client.ts:33-41`"即只看第一处。**判定轻微** — 不影响 BDD-34 判据（它只要求"发往 API 的不是原始凭证"）。✓
- **D-c（EntryShare 已是 Grant）**：我直读 `models.py:370-404` 确认字段齐全（`entry_id`/`token_hash`/`expires_at`/`max_views`/`view_count`/`created_by`/`revoked_at`）。**这是真正重要的漂移**：
  - P0 的 A6 断言是「无 OAuth 表 → 推论"无 Grant 类持久化基础"」。字面 A6 成立，**但推论不成立**。
  - **P1 的处理是正确的**：§2.6.1 把它登记为隐含需求、§7 Q3 转成 S1 必答问题、BDD-5 把它写成覆盖判据。**没有推翻 D1/D4，也没有越界替 S1 拍板**。
  - **但是**：dispatch 问我"D-c 是否动摇了 P0 的 A6 推论、进而影响某些 BDD 的写法"——B**DD-4 的六元模型回答的是"新"实体（User/Credential/Client/Grant/Scope/Resource），BDD-5 才覆盖既有实体**。BDD-5 已明确要求 share token 不得遗漏。**覆盖成立。**
  - **真正的缺口**：P0 的 **U14**（"现有路径是否隐含『无 scope = 无限 scope』默认值"）与 A6 推论直接耦合——若 `EntryShare` 已是 Grant，则"是否给 share token 加 scope"就是 S1 的问题，而 **§7 的 Q1–Q13 里没有明确问「EntryShare 是否需要在 I1/I2/I3 合取规则下被约束」**。Q3 只问"复用还是新建"。这是**隐含需求覆盖的 BLOCKER 级缺口**（见 C 项）。

**G 项结论：无 `[P0_STALE]` 被判为必要——P1 的「无漂移」判定成立（三处均为轻微）。但 D-c 的下游传导不完整（见 review BLOCKER-3）。**

## 6. H 项 — SUGGEST 处理

P1 有 2 条 `[SUGGEST: ...]`（§6 的 681 行、683 行），均写"已采纳"。核对内容：
1. 「推荐把 Share Token 纳入统一凭证/授权模型」——**这是数据模型方向的选择**，直接决定是否新建 Grant 表（§7 Q3 的另一半）。**严格说触及架构方向**，但它同时写进了 §7 Q3 作为 S1 必答问题，因此**没有被 P1 单方面拍板**。属边界情形。
2. 「推荐 C22 判据写成测量方法+实测值，不写毫秒阈值」——纯判据形态选择，**不涉及破坏性变更/业务方向**，可自行采纳。✓

**另发现**：`check-gate.py:875-890` 对 SUGGEST 做 WARNING 去重，靠 frontmatter `suggest_resolved:` 字段逐条匹配。**P1 的 frontmatter 没有 `suggest_resolved:` 字段**（我 grep frontmatter 确认）→ 2 条 SUGGEST 会各产生一条 WARNING（不阻塞）。P1 正文声称"已采纳"但未用结构化字段声明，属**声明质量缺陷**（WARNING，不阻断）。

**H 项结论：无越界的破坏性决策；但缺 `suggest_resolved` 结构化声明（WARNING）。** `[NO_NEED_CONFIRM]` 声明本身成立（D1/D4/8.3 已由用户裁定，其余属 S1）。

## 7. C 项 — 隐含需求五维度（含本任务特有面）

### 7.1 "现有 48 格矩阵"是否存在 — **不存在**
`grep -n "48\|4×3×4"` 全文仅命中 BDD-2 自身（第 269 行）。§1.2 表三只覆盖 **私有 entry × 6 种凭证 × 3 个端点**（且写明"三端点行为一致"），共 18 格；**写/删路径完全没有矩阵**。BDD-2 的 Then 要求「每格与文档矩阵逐格一致」→ 判定基准缺失。

### 7.2 BDD-1 的 Given 与探针实况 — **不成立**
`probe.py` 实际位于 `.agate-tmp/p1-s0/probe.py`，`git check-ignore -v` 确认被 `.gitignore:105` 忽略；`git ls-files | grep probe` 无该文件。BDD-1 的 Given「仓库内存在本次 S0 建立的可复跑探测脚本」**当前不成立**。
更关键：BDD-1 的 Then 要求脚本输出「**A1–A13 每条的判定**」。A1–A13 是静态代码直读结论（行号 / docstring / grep 计数），运行时探针原理上无法产出。实测 probe.py 的段标题为 `0.环境确认 / 1.注册用户 / 2.well-known / 3.表二 / 4.表三 / 5.pv_全权 / 6.U11 / 7.U1 / 8.U8 / SUMMARY`——**无 "58 个 API 操作"（那是另跑的 `api58.txt`）、无 A1–A13、无"三类撤销的生效时序"（只有 disable + API Key 撤销，share 撤销在 progress 里另测且无时序表）**。

### 7.3 C25 / CSRF — **无 BDD**
- 现状核实：`grep -rniE "csrf|xsrf"` 三处 src = **0**；`samesite="lax"` 4 处（`api/auth.py:110/168`、`share_service.py:312/323`）→ P1 §4.7 的「零机制、仅 SameSite」结论成立。
- 但 §10 的 C25 行写「§4.7 + BDD-42（+ P6 逐条验收）」——**BDD-42 只断言"拒绝→不产生 Grant / 同意→产生 Grant"，不含任何 CSRF 判据**。§4.7 自述"转成 §7 Q8 的待答问题"。**C25 是一个完成条件，却只落到"待答问题"** → 与 §10 结尾"C1–C32 全部有对应 BDD…无遗漏"的声明不符。

### 7.4 EntryShare 在 I1/I2/I3 下的归属 — **问到了"复用还是新建"，没问到"是否受合取约束"**
§7 Q3 只问「复用泛化成 Grant，还是另建 Grant 体系」。但 P0 U14 要求 S0 确认「现有路径是否隐含『无 scope = 无限 scope』默认值」——share token 正是一条**无 scope 但可读私有资源**的既有路径。若 S1 判其属 Grant 类，则 I2（缺省拒绝）与它的既有设计行为直接冲突。**§7 的 Q1–Q13 没有任何一问覆盖这条冲突。**

### 7.5 旧版本回滚 / 多实例传播 / 时区 / 并发
| 隐含面 | P1 落点 | 我的判定 |
|---|---|---|
| 新增 AS 表后**旧版本回滚** | §2.6.1 末条 "→ §7 Q11 + C31（P8 文档清单），不单独设行为 BDD" | 有落点但**无可判定断言**；这恰是可测行为（旧版本二进制启动遇未知表是否报错 / 迁移是否幂等） |
| **多实例缓存传播** | §2.6.4 + §12「未验证」+ BDD-21 要求报告注明"实例数" | 覆盖到"要求披露"，未要求断言传播正确 |
| **时区** | 无 | 未覆盖。既有 `Token.expires_at`/`EntryShare.expires_at` 是 `DateTime(timezone=False)`，`share_service.py:63/213/255` 需手工 `.replace(tzinfo=utc)` 补齐——新增 Token 有效期判定会撞同一雷区 |
| **并发** | 无 | 未覆盖。撤销与并发的竞态（BDD-20 要求"同一请求序列内即拒绝"，多请求并发时无断言） |
| 空值 / 极大值 / 编码 | BDD-31（空 scope）、BDD-23（空/缺失） | 已覆盖 |
| 兼容（旧客户端/降级） | BDD-13/14/24/38 | 已覆盖 |

## 8. D 项 — frontmatter 声明与实际一致性

### 8.1 可核对项
- `risk_level: high` — 匹配（涉凭证签发/权限判定/schema 可能变更）。
- `ceremony: full` — 匹配；`phases` 含 **P7** ✓（full 档要求）；`phases ∪ pruned = P1..P8`，`pruned` 空 ✓。
- `domains: [backend, frontend, mcp, security]` — 与 BDD 覆盖面一致（BDD-16..19 后端、40..44 前端、33..36 MCP、7/9/23/30/31/32 安全）。**无漏域。**
- `ui_render_shape: layout` + `ui_ux_dimensions: [布局结构, 交互行为, 视觉呈现]` — 三维均在 `check-gate.py:468 _FRAMEWORK_DIMS` 内 ✓；UX BDD 齐备（BDD-40 交互行为 / BDD-41 布局结构 / BDD-44 视觉呈现承载）。
- vision 能力条目：`need: browser-visual-verification`（含 visual）status `available` ✓ 合法。

### 8.2 `change_type: refactor` — **判定：不应声明**
我核实了三件事（不采信卡片复述）：
1. **check-tdd-red.py 全文无 `refactor` / `change_type`**（`grep -rn "refactor\|change_type" scripts/*tdd*` 零输出）→ "refactor 跳过红灯"**不是脚本行为，而是 `phase-cards/P3-tdd.md:28` 的口头指令**，靠主 Agent 照卡片执行。
2. **P6 的 refactor 分支在本任务不可达**：`check-gate.py:1731` 先判 `requirement_active(task_dir,"results","P6") is True → return _gate_p6_structured(...)`，refactor 分支（:1736）在其后。本任务 `contract_level=2`（`gate-events.jsonl` task_created 记录），`rules/task-data/level-1.yaml` `requires.results: true` → **P6 走结构化 results 判据，regression 双证不会生效**。所以 dispatch「未验证断言 4」的答案是：**已被 level-2 契约兜底，字段在 P6 端杀伤力为 0；但在 P3 端仍然生效**。
3. 任务实质：BDD-16/17/19（新增 `.well-known`）、BDD-26/27（新增 AS 模块）、BDD-36（MCP OAuth 端到端）、BDD-42/43/44（新增两个页面 + 路由）**全部是当前不存在、需要新建的外部行为**。`change_type: refactor` 的定义是"仅改变内部实现，不改外部行为"，**不成立**。

**且与 §8.2 自相矛盾**：§8.2 对 P3 写「**risk=high 必须走 TDD 红灯**」，而 `change_type: refactor` 令 P3 跳过红灯。两个声明不能同时成立。

**修法**：删除 `change_type` 字段（当前唯一枚举值是 `refactor`，不能改成别的值；缺省 = 功能任务），并删除 §8.1 表格里的 `change_type` 行。

### 8.3 `packages` — **与实际发版单元不对齐**
实测（不是推断）：
| P1 声明的包 | 实际单元 | 证据 |
|---|---|---|
| `peekview-backend` | **`peekview`** | `backend/pyproject.toml` `name = "peekview"`；`VERSIONS.json` key `peekview` |
| `frontend-v3` | **不是独立发版单元**，随 `peekview` 走 | `frontend-v3/package.json` `name = peekview-frontend-v3`，但 `scripts/sync_versions.py:47` 用 `("frontend-v3/package.json", ..., "peekview", 1)` 从 `peekview` 同步版本 |
| `mcp-server` | **`mcp_server` / `@peekview/mcp-server`** | `VERSIONS.json` key `mcp_server`；`packages/mcp-server/package.json` `name = "@peekview/mcp-server"` |
| `docs` | **不是发版单元** | `make ship`（`Makefile:373-377`）只按 `backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json` → PV，`packages/mcp-server/` → MCP；无 docs 分支 |

P8 卡片要求「读取 P2-design.md packages 声明，确定各包的 bump_type」「从 packages 逐包读取发布检查命令并执行」——按 4 个包声明的结果是：**3 个包没有独立的 bump/发布检查命令**。P7 也要做"P2 packages 与 P8 bump 范围一致"的交叉核对，会同样卡住。

**修法（二选一）**：
- (a) 推荐：改为 `packages: [peekview, mcp_server]`（2 个真实发版单元），前端与 docs 作为包内子目录处理；
- (b) 若要保留 4 个细粒度以支撑 P7 跨文件核对，P2 必须新增 `package_release_unit` 映射表（`peekview-backend|frontend-v3 → peekview`、`mcp-server → mcp_server`、`docs → none`），并在 P2-design.md 的 packages 节显式声明该映射供 P8 读取。

## 9. E 项 — P1 纯净性
- 具体库选型：`authlib` 只出现在 §7 Q7（问题）与 §12「未独立复核」——**未拍板** ✓
- Keycloak / Ory / authentik：**0 命中** ✓
- 具体 scope 字符串（`docs:read` / `docs:write`）：**0 命中** ✓
- 具体表结构（列名）：仅 §2.6.1 / §4.6 描述**既有** `EntryShare` 字段（属现状描述，非新设计）✓
- 具体端点路径：BDD-16/17 用「各 `.well-known` 端点」而非写死路径；BDD-40/42 用"已授权应用区域"/"授权确认页"而非写死 URL ✓（BDD-43 提到"路由已注册"但未给路径）
- §7 形态核对：Q1–Q13 全部是**问句 + "为什么 P1 不能替答"**列，**是问题清单形态而非结论清单** ✓
- **唯一越界项**：BDD-26 判据「AS 相关实现不与 `get_current_user` / 会话 JWT 逻辑位于同一文件；`auth.py` 内不出现 AS 路由或 Grant 持久化逻辑」= 文件级实现约束；BDD-19 判据引用 `main.py:563` 注册顺序。二者是**实现位置**而非可观测行为（且 P0 D1 含义 1 本就是设计约束，P1 只需要"完成后什么样算对"）。属 WARNING，不阻断（它们可机械核对）。

## 10. 汇总（我的判定）

**BLOCKER（6 条）**
1. BDD-1：Given「仓库内存在脚本」不成立（脚本在 gitignore'd `.agate-tmp/`）；Then 要求运行时脚本产出静态代码结论 A1–A13 → 不可二值判定。
2. BDD-2：Then 的比对基准「文档矩阵」（48 格）在 P1 中不存在（§1.2 表三仅 18 格且无写/删路径）→ 无判定基准。
3. BDD-28：「不存在只有同库才能成立的强耦合语义」是无探测范围的全称否定断言，且要求的是 P2 设计审查结论而非可观测行为 → 不可二值判定。
4. C25 / CSRF：完成条件只落到 §7 Q8 与"P6 逐条验收"，无任何 BDD 断言 CSRF 防护 → 与 §10「C1–C32 全部有对应 BDD…无遗漏」不符。
5. `change_type: refactor` 错误声明（任务新增外部行为）；与 §8.2「risk=high 必须走 TDD 红灯」自相矛盾；P3 端确实会跳过红灯（卡片约定），P6 端被 level-2 `requires.results` 兜底而不可达。修法：删除该字段。
6. `packages` 4 个名与实际发版单元不对齐（3 个无独立 bump/发布检查命令）→ P8 逐包检查会卡。修法见 8.3。

**WARNING（9 条）**
1. §4.5 `is_admin` 逐文件分布不可复算（总量 103 成立；7 个文件有 ±1~5 偏差，漏列 `auth.py`/`share_service.py`/`api/apikeys.py`）。
2. §4.2 `main.py:343` 实为 `main.py:345` + `main.py:351` **两处**硬编码 `"pv_"`（P1 少算一处）。
3. §4.1 `require_admin` 测试数写 8，实测 13（`test_admin_perm.py`）。
4. BDD-22 双出口：「另一未撤销的 Grant」按 Then 首句可成功，按末句判据「不存在任何旧凭证仍能完成」不得成功；「该 Grant 专属操作」未定义。
5. 人工体验 BDD-44 的 Given 需"完成一次完整 OAuth 授权"，而强制句式是「seed 数据 → 页面有内容」；`make debug-seed` 单步产出空态（seed 无 grant）。
6. 迁移/回滚、多实例传播、时区、并发四项隐含面只有"要求披露"或"文档落点"，无可判定断言。
7. `capability_requirements` 第 5 条 `available: []` 却 `status: available`，结构化字段自相矛盾。
8. frontmatter 缺 `suggest_resolved:`，2 条 SUGGEST 未结构化声明（`check-gate.py:875-890` 会各报一条 WARNING）。
9. BDD-9/23/29/30/31/39 内含多变体（4 条件 / 4 变体 / 4 子判据 / 反例对照 / 8 格），按角色「每条单一 Given-When-Then」严格读应拆号；但均可二值判定，故不阻断。

**结论：needs-revision**（6 BLOCKER 均有可执行修法，不需推翻 D1/D4/8.3，基线主体——L1–L4 关系模型、43/44 条 BDD 的可判定性、同类扫描实质结论、`[NO_NEED_CONFIRM]` 判定——成立）。
