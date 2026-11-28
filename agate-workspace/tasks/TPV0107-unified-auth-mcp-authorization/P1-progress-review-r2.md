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

# P1-progress-review-r2 — requirements-review 复审轮执行记录

> 角色：requirements-review（只读）。复审对象：`P1-requirements.md`（1011 行 / 45 条 BDD）。
> 复审基准：上一轮 `P1-review.md`（status: needs-revision，BLOCKER=7 / WARNING=10）。
> `[PROD_NOT_TOUCHED]` —— 生产 `:8080` / `~/.peekview/` / pipx 全程未触碰。运行时验证全部在
> `.agate-tmp/p1-review-r2/` 下用 `backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 临时
> `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH`。
> 未执行任何 git 写操作（无 checkout/restore/reset/stash/clean/add/commit）；未编辑任何被评审文件。

## 0. 机械判据（先跑，全部自测）

| 检查 | 命令 | 结果 |
|---|---|---|
| 散文 NEED_CONFIRM 已清 | `grep -c "\[NEED_CONFIRM\]" P1-requirements.md` | **0** |
| 合法声明保留 | `grep -c "\[NO_NEED_CONFIRM\]"` | **2**（:48 / :789） |
| BDD 标题规范且连续 | `grep -cE '^#### BDD-[0-9]+[a-z]?:'` | **45**；序列 1..45，无重号（`uniq -d` 空） |
| 非规范 BDD 标题行 | `grep -nE '^#+ *BDD' \| grep -v '^[0-9]*:#### BDD-'` | 0 |
| frontmatter | `check-frontmatter.py P1-requirements.md` | exit **0** |
| `change_type` 键 | `grep -nE '^change_type:'` | 无命中（exit 1） |
| 裁剪一致性 | `check-pruning.py .` | exit 0，`0 mismatches` |
| 每条单一 G/W/T | 自写脚本按 `^#### BDD-(\d+):` 切块计 `^- Given/When/Then` | **45/45 = (1,1,1)** |
| 主观词 | grep `可读/美观/流畅/平滑/自然/响应灵敏/友好/好看/漂亮` | 仅 1 处「自然」（:616「所以自然失败」，非判据形容词） |

## 1. BLOCKER-1（BDD-1）复核 —— 内容已修，Given 的「受 git 跟踪」尚不成立

**我亲自实跑探针**（不是读自述）：

```
$ backend/.venv/bin/python scripts/probe-runtime-baseline.py \
    --data-dir .agate-tmp/p1-review-r2/probe/data --json .agate-tmp/p1-review-r2/probe/out.json
PROBE_EXIT=0
```

JSON 实测结构（`.agate-tmp/p1-review-r2/probe/out.json`）：

- `static_facts`：**19 条**（A1, A1b, A2, A3, A4, A5, A6, A7, A7b, A8, A8b, A9, A9b, A10, A10b, A11, A12, A12b, A13），**全部 verdict=PASS**；每条含 `expected`/`actual`/`verdict` 三字段（BDD-1 要求的二值形态成立）。
- `runtime.api_operation_count` = **58**（与 §1.4 / §5.1 一致）。
- `runtime.status_matrix_cells` = **48**，`shape` = `{credentials:[none,valid_jwt,expired_jwt,forged_jwt], resources:[public,private,team], paths:[read,write,download,delete]}`。
- `runtime.revocation_timings` = **3 类**：`user_disable`（401/401）、`apikey_revoke`（before 200 → after 401，delete 4.0ms / verify 2.2ms）、`share_revoke`（before 200 → revoke 200 → after 404）。
- `runtime.well_known_no_master_key` = **8 条**（4 路径 × 2 Accept）；`well_known_master_key` = **4 条**（2 路径 × 2 Accept，全部 401），`reachable_at_all=False`。
- `isolation.prod_touched` = false；脚本对 `--data-dir` 有 `~/.peekview` 前缀拒绝分支（:658-663）。

**四组运行时结果 + 静态 19 条两类产物均可二值判定 → 首轮「运行时探针产不出 A1–A13」的缺陷已修。**

**遗留（我实测）**：`git ls-files --error-unmatch scripts/probe-runtime-baseline.py` → **exit 1（未跟踪）**；
`git status --porcelain` 显示 `?? scripts/probe-runtime-baseline.py`。即 BDD-1 的 Given「**受 git 跟踪**的
探测脚本……存在于仓库」当前不成立。`git check-ignore -v` → exit 1（未被忽略，路径本身正确，与首轮
`.agate-tmp/p1-s0/probe.py` 被 `.gitignore:105` 忽略不同）。→ 归 WARNING-新1（一次 `git add` 可闭合），
不构成新一轮内容修订理由。

**同时实测 analyst 的两条落地复核声明**（首轮「未验证断言 1」）：

- `pytest tests/ --collect-only`（在 `backend/` 下）= **1226 tests collected**（无变化，脚本未被收集）。
- `backend/pyproject.toml`：`testpaths=["tests"]`、`python_files=["test_*.py","*_test.py"]` → `scripts/` 不在收集面。
- `Makefile:193` `lint` = `cd backend && .venv/bin/ruff check peekview/ tests/` → **`scripts/` 不在 lint 门禁面**。
- 但 `cd backend && .venv/bin/ruff check ../scripts/probe-runtime-baseline.py` → **4 处 SIM115**（:193/:220/:226/:243 `open()` 未用 context manager）。当前无门禁触发（CI 无 ruff、agate pre-commit 无 ruff），故不阻断；若未来把 `scripts/` 纳入 ruff 面会红 → 归 WARNING-新2。

## 2. BLOCKER-2（BDD-2）复核 —— 表四 48 格齐全，逐格与探针实测 0 差异

我写脚本把 §1.2 表四 48 个状态码与探针 JSON 的 `status_matrix` **逐格比对**：

```
cells compared: 48
mismatches: []
```

- 表四确实 48 格（3 资源 × 4 凭证态），每格都有数字状态码，无「—」/空档。
- BDD-2 的 Then 数字「48 格（4×3×4）」与表四严格对应；§1.2 新增的「矩阵读法」段把我首轮指出的
  「表三 18 格 vs 表四 48 格口径打架」显式解释为两表不同组织维度，且 BDD-2 明确「表三不作为本条基准」→ 口径歧义已消。
- 表四 delete 列 9 个「非有效凭证」格全部记 200 并带 `※` 说明（我核对探针实测：none/expired/forged × 3 资源 delete 均 200）→ 未只记部分行，与 objective_info 一致。

**我另行按 BDD-2 的 Given 字面重跑了一次 team 列**（探针实际构造与 Given 有偏差，见下）：

```
（entry owner=B，A 为该 team 的非 owner 成员；server.api_key 未设）
none         read=404 write=404 download=404 delete=200
valid_jwt    read=200 write=200 download=200 delete=200
expired_jwt  read=404 write=404 download=404 delete=200
forged_jwt   read=404 write=404 download=404 delete=200
```
与表四 team 行**完全一致** → 表四数值在该 Given 下也成立。

**遗留（我读探针源码发现）**：探针 :475-483 建 team 用 `hdr_other`（B 建 team），但 team entry 用
**`hdr_owner`（A 创建）** → 探针里 team entry 的 owner 是 A（A 兼 owner+member），而 BDD-2 的 Given 写
「owner=B 且 A 是**非 owner** 成员」。数值不受影响（我按字面 Given 重跑得同一矩阵），但「可复跑探针」
未按 Given 字面构造 → 归 WARNING-新3。另：探针只测了「未设 master key」一种矩阵配置，而 BDD-2 要求
delete 列在两种配置下分别记录 → 属 P6 待补，非 P1 文档缺陷。

## 3. BLOCKER-3（BDD-28）复核 —— 机械判据已成立，实删断言的尾句有内部张力

- `PRAGMA foreign_key_list(entry_shares)`（探针库实测）→
  `0|0|users|created_by|id|NO ACTION|NO ACTION|NONE`、`1|0|entries|entry_id|id|NO ACTION|NO ACTION|NONE`
  ⇒ §1.2/BDD-28 的「现状对照：entry_shares 两外键均 NO ACTION」**成立**（首轮「未验证断言 3」已闭合）。
- `PRAGMA foreign_key_list(entries)` → `users|owner_id|...|CASCADE`；`team_members` → `users|user_id|...|CASCADE`
  ⇒ BDD-28 的「entries.owner_id 与 team_members.user_id 为 CASCADE，本条不回溯改造既有表」**成立**。
- 第 7 列确实是 `on_delete`（sqlite3 列序 id,seq,table,from,to,on_update,on_delete,match）⇒ 「逐行读第 7 列」的判定命令正确、可执行。
- **张力（我实测）**：`backend/peekview/database.py:32` `"foreign_keys": "ON"`。用 sqlite3 复现
  `NO ACTION` 外键 + `foreign_keys=ON`：`DELETE FROM users` → `IntegrityError: FOREIGN KEY constraint failed`，
  users 行与子行**都还在**。而 `admin_service.delete_user`（:511-534）是先显式删 entries/api_keys 再 `session.delete(user)`，
  实测（隔离实例）admin 删用户 = **204 成功**，entry_shares 行随之消失（因 entry 先被删）。
  ⇒ 「删除 users 行后 AS 行仍存在」只有在**删除被拒绝**的分支成立，此时「应用层对后续请求给出明确错误」不成立
  （用户还在，请求会成功）；若应用选择「显式先删子行」分支，则 AS 行不会留下。两条断言在一个分支下互斥。
  → 归 WARNING-新4（P2 必须裁决分支并据此改写尾句）。外层断言（PRAGMA 无 CASCADE）本身完整可判，故不再判 BLOCKER。

## 4. BLOCKER-4（C25 / CSRF）复核 —— BDD-45 判据不弱，§10 覆盖结论算术正确

- BDD-45（:609-620）两条判据：拒绝（403 或一次性校验缺失）+ 无副作用（Grant/Token 计数前后相等）；
  并**显式禁止**「仅以 `SameSite=Lax` 算通过」，要求①显式携带受害者 Cookie 构造跨源请求 ②除 SameSite 外
  有服务端校验点且**移除/篡改后同一请求变成功**（反向对照）。⇒ 不是「仅靠 SameSite 即算通过」，与我首轮要求一致。
- §10 C25 行已改为指向 BDD-45（:968）。
- 覆盖结论数字核对：`30 项有行为 BDD + 2 项下游文档落点`。我逐个点算列举清单
  = C1 C2 C3 C4 C5 C6 C8 C9 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 C25 C26 C27 C28 C29 C30 C32 = **30 项**；
  C1–C32 共 32 项 − 30 = **2 项**（C7 / C31）⇒ 与「30 + 2」严格一致，且明确「C7/C31 不得计入 P6 的 BDD PASS 总数」。
- 我复核 CSRF 现状前提仍成立：`grep -rniE "csrf|xsrf"` 三处 src = 0；`samesite="lax"` 4 处 → BDD-45 的「零机制、单一防线」事实基础准确。
- BDD-45 与 BDD-42 边界清晰：BDD-42 是**用户主动拒绝**（正常流程），BDD-45 是**跨源攻击请求**（无受害者意图）+ 反向对照 → 语义不重复。

## 5. BLOCKER-5（`change_type: refactor`）复核 —— 已删除且正文一致

- `grep -nE '^change_type:'` → 无命中。
- §8.1 表格已无 `change_type` 行，改为一段「字段已删除」的说明（:846），并写明后果：P3 走功能任务 TDD 红灯口径、P6 走结构化 `results` 口径。
- §8.2 P3 行同步补「`change_type` 已删除 ⇒ 走功能任务口径，红灯不跳过」→ 首轮「§8.2 与 refactor 自相矛盾」已消。
- 全文其余 `change_type` 命中只在上述两处说明性文字中，无残留不一致表述。

## 6. BLOCKER-6（`packages`）复核 —— 4 模块 + 2 发版单元，说明与实测一致

`packages: [peekview, mcp_server, frontend-v3, docs]`，§8.1 新增「发版单元说明」。逐条实测：

| §8.1 声明 | 我的实测 |
|---|---|
| `peekview` ↔ `backend/pyproject.toml` name + `VERSIONS.json` 键 | `name = "peekview"`；`VERSIONS.json` = `{peekview: 0.28.0, mcp_server: 0.12.0}` ✓ |
| `mcp_server` ↔ mcp package + VERSIONS 键 | `"name": "@peekview/mcp-server"`；键 `mcp_server` ✓ |
| `frontend-v3` 版本由 `sync_versions.py` 从 `peekview` 联动 | `SOURCE_SLOTS` 含 `("frontend-v3/package.json", ..., "peekview", 1)` ✓ |
| `Makefile:373` `PV_CHANGED` 含 `frontend-v3/` | `git diff --quiet $$LAST_PV..HEAD -- backend/ frontend-v3/ scripts/seed-data/ VERSIONS.json` ✓ |
| `docs` 无 ship 分支 | ship 判定只有 PV_CHANGED / MCP_CHANGED 两条，无 docs ✓ |
| 先例 TPV0104 用 `[peekview, frontend-v3, docs]` | `agate-workspace/tasks/TPV0104-*/P1-requirements.md:21-24` 确认 ✓ |

⇒ 「独立发版单元只有 2 个、P8 只对 `peekview`/`mcp_server` bump」的说明足以防止 P8 误跑 4 个独立发版。
主 Agent 未采纳我首轮的建议 (a)（收窄为 2 个），改取 (b)+说明；其理由（P7 跨文件核对面、TPV0104 先例）我核实成立 → **本条按此裁定通过**。

## 7. 第二优先：7 条指定 WARNING

| W | 声称修法 | 我的复核 | 判定 |
|---|---|---|---|
| W-2 | §4.2 改为 `main.py:345` + `:351` 两处硬编码 | `grep -n '"pv_"' main.py` → 仅 `345` / `351`；`:343` 是注释行 ✓ | 通过 |
| W-3 | §4.1 测试数 8 → 13 | `grep -c "require_admin" backend/tests/test_admin_perm.py` = **13** ✓ | 通过 |
| W-4 | BDD-22 改单出口差分 | 四种差分穷举，唯一 FAIL = `生效=拒绝→撤销=放行`；不再预测「其他凭证该不该成功」；未再出现未定义的「Grant 专属操作」 ✓ | 通过 |
| W-5 | BDD-44 改「按文档 seed + 文档记载的授权步骤」+ 文档交付物 | `grep -nE "oauth\|grant\|授权" scripts/seed-debug.py` = 0 命中 ✓；Given 已含「按同一份文档执行其中记载的授权步骤」，并登记为 P8 文档物 ✓ | 通过（另见 WARNING-新5：entry 数量） |
| W-7 | BDD-32 加现状冲突预告 | BDD-32 末尾加「⚠️ 本条与现状冲突…P2 必须定义 admin 位置」+ §7 新增 **Q16** ✓；我核实 `entry_service.py:97` 确为 `if entry.is_public or is_admin: return True` ✓ | 通过 |
| W-8 | frontmatter 加 `suggest_resolved` | 已含 2 条，文本与 §6 的 2 条 SUGGEST 逐条匹配 ✓；副本跑 gate 时**未再出现**「2 个 SUGGEST 项」WARNING（首轮有）✓ | 通过 |
| W-10 | BDD-16/17/18 加配置前提 | §3.5 新增公共前提块；三条各自写「两种配置下观测」。探针实测已设 master key → 两种 Accept **均 401**、`reachable_at_all=False` ✓ | 通过 |

## 8. 第三优先：回归检查（逐项实测）

用「按 BDD 切块逐块 diff」对比首轮版本（`.agate-tmp/p1-r2/P1-requirements.md.bak`，875 行 / 44 条，确认即首轮版）：

改动块 = **BDD-1 / 2 / 22 / 28 / 32 / 44**（+ BDD-15 块内 diff 仅为紧接 §3.5 新增的前言块，BDD-15 正文一字未动）；
其余 **38 条逐字未变**。

| 检查项 | 结果 |
|---|---|
| BDD-7 / BDD-8 仍一字未动 | **UNCHANGED** ✓（仍避开 P0 §3.3 两陷阱：只覆盖 require_auth 路径 / 保留匿名与 404 防枚举） |
| BDD-16 / BDD-17 仍分列 | 是，两条独立编号各一组判据 ✓ |
| BDD-20 / BDD-21 形态仍为「测量方法 + 实测值 + 环境」 | **UNCHANGED**，未退化成凭空毫秒阈值 ✓ |
| BDD-30 / 31 / 32 反例对照保留 | 30/31 **UNCHANGED**（反例对照在）；32 仅**追加**现状冲突预告，原 Then 与反例未删 ✓ |
| BDD-5 对 `EntryShare` 的覆盖判据保留 | **UNCHANGED** ✓ |
| D1 / D4 / 8.3 未被改动 | D1 → BDD-26/27 UNCHANGED，28 按我给的修法改为可测形式（含义 3 保留）；D4 → BDD-29 UNCHANGED；8.3 → 30/31 UNCHANGED、32 仅加预告；§11 一致性声明同步更新 ✓ |
| `ui_render_shape: layout` + 三维度 | 保留（frontmatter + §9.2 均未变）✓ |
| `ceremony: full` + `phases` P1–P8 | 保留；`phases ∪ pruned = {P1..P8}`，pruned 空 ✓ |
| BDD 编号连续性 | 1..45，无跳号/重号；相对顺序未改，语义变动仅限 1/2/22/28/32/44（均有本轮修订依据）✓ |
| BDD-45 与 BDD-42 语义重复？ | 不重复（见 §4）✓ |

## 9. 第四优先：新发现实质问题的处理判断

`allow_local` 旁路（`server.api_key` 为空时无凭证 DELETE 任意 entry 返 200 且真删除）：

- 我独立复现：anon `DELETE /api/v1/entries/d1` → **200**，owner 随后读该 entry → **404**（确实被删）。
  `api/entries.py:474-478`：`allow_local = no_server_auth and current_user is None`。
- P1 已如实登记：§1.2 表四 `※` 注（含「必须按旁路解释，不得当作权限判定结果」）、BDD-2 的 delete 列口径约束、§7 **Q15**。
- **我同意主 Agent「不纳入本次范围」的裁定**：它改变的是既有 local 部署语义，属产品/兼容判断；
  用户 §10 明确不许无限扩大；且统一 L4 判定会自然覆盖 delete 路径。
- **但补一条硬事实（把 objective_info 的「未验证」闭合一半）**：
  `/etc/systemd/system/peekview.service` 中 **无 `Environment=` / `EnvironmentFile=`**（`grep -nE "Environment|EnvironmentFile"` exit 1），
  `~/.peekview/config.yaml` 的 `server` 块只有 `base_url`/`port`（无 `api_key`）⇒ 生产实例几乎必然启用该旁路。
  两个独立 artifacts 一致，但仍非端到端确认（未连 :8080 验证）。
- 唯一缺口：Q15 是「问题」而非「验收」，无 gate 兜底 → 归 WARNING-新6（要求 P2 评审明确记录该裁决，否则可能静默滑过）。

## 10. 仍未闭合项（首轮 WARNING 里未被指派修的 3 条 + 本轮新发现）

- **W-1（`is_admin` 逐文件分布不可复算）仍未修**，且新增的「计数口径声明」与表格仍不自洽：
  §4.5 声明「本文一律采用行数口径」，但表格 `services/admin_service.py = 12`，而该文件含 `is_admin` 的
  行数实测只有 **10**（`grep -c` = 10）—— 12 > 文件实际行数，任何取子集的口径都无法得到 12。
  其余行也是「部分可复算」：`api/entries.py` 19（表 15）、`entry_service.py` 19（表 14）、`api/files.py` 8（表 9）、
  `api/shares.py` 6（表 3）、`database.py` 5（表 4）、`team_service.py` 2（表 1），且表未列 `auth.py 3` /
  `share_service.py 6` / `api/apikeys.py 1`。表内数字 + 「其他 ~21」恰凑到 103，总数成立但逐行不可核。
  → 维持 WARNING（analyst 已在 progress 明确登记为「不在必修清单内」）。
- **W-6（迁移回滚/多实例传播/时区/并发无 BDD 落点）未修**：`grep -nE "时区|timezone|并发"` 全文 **0 命中**
  （首轮也是 0）→ 时区与并发两维仍是空白；迁移回滚已改由 §10 C31 明示落 P8 文档，多实例由 BDD-21 报告字段部分覆盖。
- **W-9（BDD-9/23/29/30/31/39 多变体应拆号）未修**：BDD-22 的说明里已给出不拆的理由（拆则标题数变 46，与固定门槛冲突，
  且经反向对照后仍可二值判定）。

## 11. 新发现（本轮，实测）

| # | 项 | 证据 | 级别 |
|---|---|---|---|
| 新1 | BDD-1 的 Given「**受 git 跟踪**」当前不成立 | `git ls-files --error-unmatch scripts/probe-runtime-baseline.py` exit 1；`git status` 为 `??` | WARNING（主 Agent 在 P1 commit 加 `git add` 即闭合） |
| 新2 | 探针脚本在 backend ruff 配置下报 4 处 SIM115 | `cd backend && .venv/bin/ruff check ../scripts/probe-runtime-baseline.py` → 4 errors | WARNING（当前无门禁扫 `scripts/`） |
| 新3 | 探针构造的 team entry owner 与 BDD-2 Given 不符 | 探针 :475-498 建 team 用 `hdr_other`、建 team entry 用 `hdr_owner` ⇒ owner=A；Given 写 owner=B | WARNING（数值不受影响，已按字面 Given 重跑得同一矩阵） |
| 新4 | BDD-28 实删断言尾句在两分支下互斥 | `database.py:32` foreign_keys=ON + NO ACTION ⇒ 父删被拒（IntegrityError），而 `admin_service.delete_user` 实测 204 成功 | WARNING（外层 PRAGMA 断言不受影响） |
| 新5 | BDD-44 写「18 个 entry」，实际 seed 为 **24** | `ls scripts/seed-data/*/meta.json` = 24；`seed-debug.py:169` 遍历所有含 meta.json 的目录；脚本 docstring `:13` 的「18 entries」已过期 | WARNING（源头是 seed 脚本 docstring stale，建议 P4 顺手更正） |
| 新6 | §7 Q15（allow_local）无验收落点 | Q15 是问题清单项；BDD 集合中无对应判据 | WARNING（要求 P2 评审留痕） |

## 12. 结论

7 条 BLOCKER 全部实质修好（BLOCKER-1 的「受 git 跟踪」措辞待一次 `git add` 闭合，归 WARNING）；
7 条指定 WARNING 全部通过；回归检查无退化；新发现 6 条均 WARNING 级、无实质缺陷 → **approved**。

产出：`P1-review.md`（覆盖首轮）。自检：`check-frontmatter.py` exit 0；副本 `check-gate.py P1` exit **2**
（`reviewed_bdds` 改为 1..45 后；首轮 1..44 在副本上会 exit 1 —— 已实测该失败原因，故本次必须写 45 项）。
