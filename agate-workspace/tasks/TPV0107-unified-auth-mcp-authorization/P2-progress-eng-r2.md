---
phase: P2
task_id: TPV0107
type: progress
parent: P1-requirements.md
trace_id: TPV0107-P2-progress-20261129
status: done
created: 2026-11-29
agent: plan-eng-review
---

# P2-progress-eng-r2 — plan-eng-review 复审（TPV0107 第 2 轮）

`[PROD_NOT_TOUCHED]` 全部实测在 `/home/kity/oclab/peekview/.agate-tmp/p2-eng-r2/` 隔离实例内完成
（`backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR`/`DB_PATH`
+ `PEEKVIEW_AUTH__CAPTCHA_ENABLED=0` + `PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0`）。
未触碰 `:8080` / `~/.peekview/` / pipx。

## 0. 评审对象指纹

| 项 | 启动时 | 结束时 |
|---|---|---|
| `P2-design.md` md5 | `f68a7b425019509fb8e8a82dbad60077` | **待复核（见 §9）** |
| 行数 / 字节 | 1474 / 183119 | 同 |
| mtime | 2026-11-29 08:08:00 | 同 |

## 1. 读入

- `review-roles/plan-eng-review.md`（角色定义）
- `P2-dispatch-context-plan-eng-review-r2.md`（508 行，含 objective_info）
- `P2-review-eng.md`（上轮 rejected，358 行，B1/B2/B3 + N1–N4）
- `P2-design.md` 全文 1474 行
- `P1-requirements.md`（1031 行 / 45 BDD / 表四含 3 处 `[BASELINE_CHANGE]`）
- `P0-brief.md` §5.1 W1–W6 / §5.2 非目标
- 源码：`auth.py`、`main.py`、`services/{entry,team,apikey,share}_service.py`、`api/{entries,files,teams,apikeys}.py`

## 2. 第三优先：回归检查（先跑，因为 gate 命令要复跑）

| # | 检查 | 结果 |
|---|---|---|
| 1 | `make test-quick` | **1223 passed, 3 skipped**，exit 0（37.0s） |
| 2 | `make lint` | All checks passed，exit 0 |
| 3 | L4 散写 13 处行号逐条核对 | 全部命中（`entry_service:97/424/806/808/813/1010/1015/1017`、`share_service:51/129/169`、`team_service:86`、`apikey_service:143`、`entries.py:392`） |
| 4 | `decide()` 唯一出口 + 13 处收敛 | 设计未变，M2 表仍逐处登记 |
| 5 | admin 定位（L3 因子非 L4 旁路） | 修订后**方向未变**，且形式化真做到「L4 无 `is_admin` 形参」（`grep is_admin` 在 :639-687 形式化块 0 命中） |
| 6 | Q14 裁决（EntryShare=Grant + `{"read"}`） | 未变 |
| 7 | authlib rfc6749 核心 + 自写适配层 | 未变（设计 §1.4/§2 Q7 实测锚点一致） |
| 8 | Q2 有状态无缓存 | 未变（`oauth/store.py`） |
| 9 | D4 的 4 类 scope 由 58 行表推出 | **独立复核 58 = path×method 计数**，`app.openapi()` 路径 46 条 / 操作 58 项 ✓；分组 11+10+3+2+2+16+14=58 ✓ |
| 10 | 候选 A 选定 / B 真方案 / C 被 D1 排除 | 未变（B 在"工作量/依赖"两维确实更优，取舍陈述清楚） |
| 11 | §7.1 `allow_local` 撤回结论 | 未变（`:993` 早退在 `:1010/1015/1017` 之前，我上轮已核） |
| 12 | D1/D4/8.3 未推翻 | §7.3 逐条声明，未发现推翻 |
| 13 | `dispatch_plan` 15 批 / `parallel_limit: 15` | ✓ 批数 15 ≤ limit 15；**15 批 output 全部 ≤3**（脚本解析）；仅 `b12b` 无 `tests_filter`（可选键，合规） |
| 14 | `gate_commands` 可执行 | `make test-quick` / `make lint` 复跑 exit 0；无 `&&` 拼接；per-key `_timeout_seconds` 齐备 |
| 15 | N1（line 146 "自然收敛"残留） | **已修**：line 146 现为"这不收敛旁路"，全文 `自然收敛` 0 命中 |
| 16 | N4（BDD 引用缺口） | BDD-4 / BDD-9 已补落点（Q3 补充六元四问表 / Q1 补充 `at_` 四项校验） |

**回归结论：上轮确认通过的 11 项全部仍成立，未见回归。**

## 3. 第一优先 B1 — `scopes` 归一表

- 复核 `.agate-tmp/p2-arch-r2/b1_scopes_matrix.py`（17 条）：**实跑 exit 0，17/17 符合**。
- 关键语义确认：
  - `ApiKey.scopes IS NULL` ⇒ **全权**（`ALL_SCOPES`），非"无 scope" ⇒ BDD-38/BDD-11 不破。
  - `""`（空串）⇒ `frozenset()` ⇒ 全拒；`OAUTH.scopes=None` 与 `∅` 均拒 ⇒ I2/BDD-23 成立。
  - `SESSION_JWT` / `MASTER_KEY` 的 scopes 来源已明确定义为 `resolve_principal()` 赋 `ALL_SCOPES` 常量（不读列）。
- 判定：**B1 已修好**。I2 与 D4 的调和方式（按 `kind` 分流 + `None`/`frozenset()` 二分）是真的语义分离，不是换个说法。

## 4. 第一优先 B2 — L3/L4 形式化（**发现新阻塞**）

### 4.1 方向正确、L3 侧真修好

我逐字实现 §2 Q16:613-687 的形式化（`.agate-tmp/p2-eng-r2/q16_literal.py`），
对 BDD-2/BDD-13/BDD-14/I2/I3/Q4/Q14 等 21 个判据场景全部符合：

- 普通用户 owner 读/写自己 → 放行（旧 B2 的死因已消除）
- admin 读任意私有（`team_id IS NULL`）→ 放行
- admin 读**非成员 team** entry → 拒（I3 成立）
- `pv_` NULL 全权 / OAuth None 与 ∅ 均拒 / SHARE_TOKEN 放行
- 被禁用用户 → 拒

L3 定义处也确实合并为 **1 处**（`grep "UserPermission(credential, action)"` = 2 命中，
但其中 :904 是完成标志里的断言字符串；正文形式化只在 :619）✓

### 4.2 新阻塞 X1：`USER_ACTIONS` 漏 `download`，6 格与 P1 表四不符

设计 :629 写 `USER_ACTIONS = {read, write, share, delete, account}`，**无 `download`**。
而 :642 与 :679-683 的 L4 又专门写了 `read / download 档`。

我把两份口径都跑了一遍（`q16_V1_literal.py` / `q16_V2_...py` / `q16_V3_...py`）：

| 变体 | `USER_ACTIONS` | 与 P1 表四不一致格数 |
|---|---|---|
| V1（设计 :629 逐字） | 无 download | **6** |
| V2 | + download | 3 |
| V3 | + download（含 `ANONYMOUS_ACTIONS`） | **0** |

V1 的 6 格：`public/none`、`public/valid_jwt_A`、`public/expired`、`public/forged`、
`private/valid_jwt_A`、`team/valid_jwt_A` 的 **download** 全部由 200 变 404。

**这就是 B2 的同型缺陷换了个位置**：上轮 `is_admin` 让普通用户全失权；本轮 `USER_ACTIONS`
让 `download` 这个动作对**所有主体**（含匿名读公开）失权。B1/B2 的验收脚本
（`b2_l3_scenarios.py`）给 `USER_ACTIONS` 悄悄多写了 `download`，所以 24/24 全绿——
我把它改成设计原文再跑，**S24 立刻变红**：

```
V1(设计逐字):  P1 硬性 7 场景 7/7；扩展 23/24（S24 ✗ 不符）  exit 1
原脚本:        P1 硬性 7 场景 7/7；扩展 24/24             exit 0
```

⇒ 验收脚本与设计文档**不是同一份形式化**。这是"先证后说"的反例：24/24 只证明了脚本自洽。

再加上 L2 侧同源问题（`required_scope("download")` 只能取 `ACTION_TO_SCOPE["download"]`，
而设计全文**未定义** action→scope 映射表），这三个位置必须一起修。

## 5. 第一优先 B3 — `tests_filter`

- b5 的 `test_files_api.py` **已移除** ✓，换成 5 个真实文件。
- 我逐个核对 15 批引用的 **21 个不同 backend 测试文件**：
  - **13 个存在**，逐个 `--co` 或全跑 **全部 exit 0**
  - **8 个 `test_tpv0107_*.py` 不存在**（P3 待建，符合"测试与实现同批"，非缺陷）
- `b11` 的 `npm run test:unit` target 存在（`package.json:25`）✓
- 判定：**B3 已修好**。

> 但设计 §8:1400 自报口径有误：声称"已存在 **9** 个 / 待创建 **8** 个"，实际是
> **13 / 8**（漏算了 b5 新增的 `test_file_service.py` / `test_entry_file_order.py` /
> `test_raw_api.py` / `test_share_access.py`）。数字口径瑕疵，非阻塞。

## 6. 第二优先 ① — L4 action 分档表

分档表（:668-674）**科目齐全**：read / download / write / delete / share 五类全覆盖，
7 行实测依据 + 5×5 矩阵。我独立复现（`.agate-tmp/p2-eng-r2/visibility_vs_disposition.py`）：

| 检查 | 实测 |
|---|---|
| 非 owner(alice) 读 bob 的公开 entry | 200 |
| 非 owner(alice) 下载 bob 的公开 entry | 200 |
| 非 owner(alice) **写** bob 的公开 entry | **404** |
| 非 owner(alice) **删** bob 的公开 entry | **404**（DB 复核：entry 仍在 ⇒ 授权拒绝） |
| team 成员(alice) 读 / 下载 team entry | 200 / 200 |
| team 成员(alice) **写** / **删** team entry | **404 / 404**（DB 复核：entry 仍在） |
| owner(bob) 写 / 删自己的 | 200 / 200 |

⇒ **分档本身正确**，"可见性谓词不授予处置权"是全仓统一原则，设计陈述属实。

**但归档档缺失（新阻塞 X2，见 §8）。**

## 7. 第一优先 ② — P1 基线变更是否恰当

我按 P1 表四 Given **重跑 48 格**（`.agate-tmp/p2-eng-r2/table4_probe.py`，每请求干净 cookie jar）：

```
| 资源 | 凭证 | P1 表四 (r/w/dl/del) | 我实测 | 判定 |
| public  | none        | (200,404,200,200) | (200,404,200,200) | ✓ |
| public  | valid_jwt_A | (200,200,200,200) | (200,200,200,200) | ✓ |
| public  | expired     | (200,404,200,200) | (200,404,200,200) | ✓ |
| public  | forged      | (200,404,200,200) | (200,404,200,200) | ✓ |
| private | none        | (404,404,404,200) | (404,404,404,200) | ✓ |
| private | valid_jwt_A | (200,200,200,200) | (200,200,200,200) | ✓ |
| private | expired     | (404,404,404,200) | (404,404,404,200) | ✓ |
| private | forged      | (404,404,404,200) | (404,404,404,200) | ✓ |
| team    | none        | (404,404,404,200) | (404,404,404,200) | ✓ |
| team    | valid_jwt_A | (200,404,200,404) | (200,404,200,404) | ✓ |
| team    | expired     | (404,404,404,200) | (404,404,404,200) | ✓ |
| team    | forged      | (404,404,404,200) | (404,404,404,200) | ✓ |
48 格逐格比对：不一致 0 格
```

- **(`team`, `有效 JWT(A)`) 行 4 值 = 200 / 404 / 200 / 404 —— 与实测完全一致**，
  write 与 delete 两格的 `[BASELINE_CHANGE]` 都真的改到了（`P1-requirements.md:158` 我逐字核过）。
- **其他行没有类似漏改**（48 格零差异）。
- 主 Agent 自述的"漏改 delete 格"过程事实已闭合：该格现为 404，且有 `[BASELINE_CHANGE]` 说明。
- 变更**恰当**：不是为让 BDD 好过而改判据——依据"可见性谓词不授予处置权"我独立实测成立
  （§6 表），BDD-2 的 Given/When/Then 一字未改，BDD 总数仍 45（`grep` 实测 45）。

## 8. 第四优先 — 新发现

### X2（新阻塞）`resource.status ∈ {archived, expired} ⇒ False` 会把 archived 读全打死

设计 :640 无条件写 `resource.status ∈ {archived, expired} ⇒ False`。而现状：
`EntryStatus` 只有 **active / archived / published**（`models.py:31-36`）——**没有 `expired`**；
archived 的可见性是「状态 + 星标」模型。实测（`.agate-tmp/p2-eng-r2/archived_probe.py`）：

| 场景 | 现状 read |
|---|---|
| owner 读 archived | **200** |
| admin 读 archived | **200** |
| 星标用户读 archived | **200** |
| 匿名读 archived | 404 |

按 :640，前三行**全部变 404** ⇒ 直接打红既有 `tests/test_entry_lifecycle.py::test_owner_get_archived_entry_200`、
`::test_admin_get_archived_entry_200`，以及 `test_star_review_fixes.py` 的 N9 回归语义。
设计 :640 又把归档语义写成了 L4 **第一条无条件判定**，P4 照此实现必炸。

### X3（新阻塞）Team / ApiKey 两类资源未映射进 `ResourcePolicy`，且状态码映射缺失

- 设计把 `team_service.py:86` 与 `apikey_service.py:143` 也收敛进 `decide()`，但
  `ResourcePolicy` 的唯一形式化只定义了 entry 形状的 `Resource(key, owner_id, is_public, team_id, ...)`。
  Team 资源没有 `team_id` ⇒ 落进 `(scope="ALL" ∧ team_id IS NULL)` 分支 ⇒ **admin 获得改/删他人 team 的能力**。
  实测现状（`.agate-tmp/p2-eng-r2/team_apikey_drift.py`）：admin 对他人 team 的
  `GET/PATCH/POST members` 全为 **404**。⇒ 收敛后会静默放宽，且未在任何 R 项/BDD 中登记。
- `apikey_service.py:143` 现状抛 `ForbiddenError`（**403**），`tests/test_apikey.py::test_cannot_revoke_others_key` 断言 403；
  而 `decide()` 只返 bool，设计**未给按资源类型的状态码映射**（entry=404 / team=404 / apikey=403）。
  P4 无从判定该抛哪个，BDD-30（"403 或 404"）会变成实现自选。

### X4（新阻塞）`decide()` 无 `resource=None` 路径，而多数 58 API 没有"资源"

`M2` 收敛面里含 `entries.py:47`、`create_entry`、`POST /stars`、`GET /teams` 等**无单一资源**的端点。
但 L4 形式化 `resource_policy(resource, ...)` 假设 resource 恒存在。设计全文
`grep "resource is None"` = **0 命中**。P4 要么在每个非资源端点传 `None`（未定义行为），
要么绕过 `decide()`（违 BDD-3「唯一验证位置」）。

### N5（非阻塞）`required_scope(action)` / action→scope 映射表缺失

`required_scope` 被 :80 / :380 / :636 引用三次，但**从未定义**；`ACTION_TO_SCOPE`/等价映射表全文 0 命中。
X1 的 download 问题正源于此。建议在 §2 Q4 或 §2 Q13 补一张 6 行表。

### N6（非阻塞）§6 完成标志 11 的 grep 断言是自指、无判别力

第 11 条断言「设计文档内 `grep -c "UserPermission(user, action)  ="` = 1」。该字符串只可能出现在
这句断言自身里 ⇒ 恒为 1，证明不了"L3 只有一处"。我实测该 grep = 1，但设计正文的形式化在 :619
（`UserPermission(credential, action) ->`），与断言里的字符串**不是同一个**。建议改为
`grep -c "UserPermission(credential, action) ->" == 1`（当前实测 1，能否成立）。

### N7（非阻塞）§7.5 §1033 对 P1 的引文已过期

§7.5:1033 引 `P1-requirements.md:158` 为 `... | 200 | 200 |`（delete 格仍 200），
但 P1 现在该行是 `... | **404 〔BASELINE_CHANGE〕**`。§7.5:1046 也仍写"delete 200（未改）"。
§7 头注 §928 同样留了"待复核"。**基线变更已完成后这三处未同步**，P4 读到会以为 delete 格仍待裁决。

### N8（非阻塞）`[SCOPE+]` §7.4 的 admin 端点应在 §7.3 边界声明里同步

§7.3 的 D1/D4/8.3 一致性声明未提新增 3 个 admin 路由对 D4「最小 Scope」的影响
（C2 已说"不计入 58 / 不被 scope 授予"，但声明表未落）。属表述完整性，非阻塞。

### N9（非阻塞）§8:1400 的存在性口径数字错

自报"已存在 9 个"，实测 **13 个**（见 §5 末）。同理"15 批共引用 18 个不同文件"实测 **21 个**。

## 9. 指纹复核（评审期间是否变动）

| 项 | 启动 | 结束 | 变动 |
|---|---|---|---|
| `P2-design.md` md5 | `f68a7b425019509fb8e8a82dbad60077` | `f68a7b425019509fb8e8a82dbad60077` | **无** |
| 行数 / 字节 | 1474 / 183119 | 1474 / 183119 | 无 |
| mtime | 2026-11-29 08:08:00 | 2026-11-29 08:08:00 | 无 |
| `P1-requirements.md` md5 | `b3b076ff32dfcf471c9e8a7db522cab6` | 同 | 无（全程只读） |

⇒ **评审期间被评审文件零变动**，无版本漂移。

## 9.1 门槛自检

| 检查 | 结果 |
|---|---|
| `status:` ∈ approved/rejected | `rejected` ✓ |
| `agent:` ≠ main | `plan-eng-review` ✓ |
| `reviewed_md5:` | `f68a7b425019509fb8e8a82dbad60077` ✓ |
| 行首 `- PASS` / `- FAIL` | 无 ✓ |
| `check-frontmatter.py` | **exit 0** ✓ |
| 结论引用具体锚点 | 有（Q16 行号 / BDD 编号 / `entry_service.py:419-431` / `team_service.py:217-219` / P1:158 等）|
| 只读纪律 | 未运行任何 `git checkout/restore/reset/stash/clean/add/commit`；只对 `P2-review-eng.md` 用 `agate-md-field-set.py` 写 frontmatter |

## 10. 临时产物清单（`.agate-tmp/p2-eng-r2/`）

| 文件 | 用途 |
|---|---|
| `table4_probe.py` / `table4_out.json` | 48 格表四独立重跑（干净 cookie jar） |
| `q16_literal.py` / `q16_V1_literal.py` / `q16_V2_plus_download_user.py` / `q16_V3_plus_download_both.py` | Q16 形式化三变体对账 |
| `b2_scen_asis.py` / `b2_scen_design_verbatim.py` | architect 验收脚本 vs 设计原文的差异复现 |
| `visibility_vs_disposition.py` | 「可见性 ≠ 处置权」全仓验证 |
| `archived_probe.py` | archived 读可见性（X2） |
| `team_apikey_drift.py` | Team/ApiKey 收敛漂移（X3） |
| `del_grid_check.py` / `delgrid_out.json` / `del_team_check.py` | delete 列 DB 级排除性证据 |
| `q13_count.py` | 58 计数独立复核 |
| `expired_entry_probe.py` | `expires_at` 过期不生效 + `EntryStatus` 无 expired |

## 11. 判定

- **B1 已修好 / B2 方向对但引入同型新缺陷（X1） / B3 已修好**
- **新增 4 条阻塞**：X1（`USER_ACTIONS` 漏 `download`，6 格与 P1 表四不符）/ X2（`:640` 把 archived 读全打死）/
  X3（Team/ApiKey 未映射进 `ResourcePolicy` + 状态码映射缺失）/ X4（`decide()` 无 `resource=None` 路径）
- 非阻塞 5 条（N5 `required_scope` 缺失 / N6 §6 第 11 条 grep 自指 / N7 §7.5 引文过期 /
  N8 §7.3 未同步 §7.4 / N9 §8 存在性数字口径错）+ N5b（`share` 档缺实测）
- 结论：**rejected**（阻塞 4 条，均可一轮闭合）
