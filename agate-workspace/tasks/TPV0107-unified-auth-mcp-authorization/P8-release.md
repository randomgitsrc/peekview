---
phase: P8
task_id: TPV0107
type: release
parent: P6-acceptance.md
trace_id: TPV0107-P8-20261130
status: done
created: '2026-11-30'
agent: implementer
bump_type: minor
packages:
- peekview
- mcp_server
- frontend-v3
- docs
delivery:
  method: release-notes
  ref:
  - CHANGELOG.md
  - docs/architecture/authz-model.md
  - docs/process/oauth-deployment.md
  reason: >-
    四个包同属一个 git 仓库：`peekview` 与 `mcp_server` 各有一个 VERSIONS.json 版本槽
    （0.28.0 / 0.12.0，两个独立发布渠道 PyPI / npm），`frontend-v3` 随 peekview 版本走
    （`scripts/sync_versions.py:44-49` 的 4 个槽之一）、`docs` 无版本槽不单独发版。
    本任务对外可见交付载体 = CHANGELOG `[Unreleased]` 的 11 条条目（新增 5 / 变更 2 / 修复 4）
    + 两份新文档（`authz-model.md` 190 行、`oauth-deployment.md` 228 行）。
    无 schema 破坏性迁移（`ApiKey.scopes` 可空列 + 3 张新表，均幂等）；tag / PyPI / npm
    上传属独立流程 + 人工授权，不在 P8 范围。
debt_check: >-
  registered: [DEBT0023 (high, allow_local bypass), DEBT0024 (low, add_dirs root allowlist),
  DEBT0025 (medium, share-on-archived), DEBT0026 (low, AS signing key fallback),
  DEBT0027 (low, verify-wheel false green), DEBT0028 (medium, check-changelog fullwidth paren)];
  registry_total: 22 -> 28；
  no_register: [settings-mobile-duplicate-title（v0.28.0 逐字同构，既有 UI 瑕疵，见 known-failures.md #7）]
prod_touched: false
ci_status: local-only
---

# P8 — 交付收尾（TPV0107 统一访问认证与 MCP 授权体系）

> **只读纪律声明**：本文件是本子 Agent 唯一写入的文件。未执行 `git commit` / `git tag` /
> `git push` / `make bump-version` / `make ship` / `make publish`；未编辑源码/测试/CHANGELOG。
> 未触碰 `:8080` / `~/.peekview/` / pipx / PyPI / npm token（`[PROD_NOT_TOUCHED]`）。
> 实测 `git status --porcelain -uall` 本阶段前的基线：仅 `M CHANGELOG.md`、
> `M .../gate-events.jsonl`、`?? .../P8-dispatch-context-implementer.md` 三项（均为上游阶段产物）。

---

## 1. `bump_type` 判定：**minor**（结论：主 Agent 判断成立，但发布说明有 BLOCKER 级缺漏）

### 1.1 结论

`bump_type: minor` **成立**——但成立的理由与 dispatch-context 给出的理由**不完全相同**，
且照当前 CHANGELOG 直接发版会**漏报一处真实的破坏性变更**。两条分开说。

### 1.2 `[BASELINE_CHANGE]` 200→404 的定性：**不是运行时行为变更，是修正记错的基线**

dispatch-context 要我判断「team × 有效 JWT 的 write/delete 由 200 改 404 算修正错误语义还是破坏性变更」。
**两者都不是**——它是一个**基线记录错误**：那两格在 v0.28.0 上本来就是 404。

**实测方法**：`git archive v0.28.0 backend` 解出 v0.28.0 源码树到 `/tmp/tpv0107-baseline-check/`，
用 `backend/.venv/bin/python` + `PEEKVIEW_DEBUG_MODE=1` + 显式 `PEEKVIEW_STORAGE__DATA_DIR/DB_PATH`
指向 `/tmp`（零生产接触），跑一个独立探针：先注册 `adminholder`（第一个用户，自动 admin），
再注册 `bob_owner` 与 `carol_member`；bob 建 team、bob 建 team entry、carol 为成员且**非** owner。

```
### v0.28.0（非 admin 成员 carol_member 访问 bob 的 team entry）
users: [(1, 'adminholder', 1), (2, 'bob_owner', 0), (3, 'carol_member', 0)]
entry: [(1, 'team-probe', 2, 1, 0)]   # owner_id=2(bob), team_id=1
members: [(1, 3)]
  carol_member(non-admin, team member) read      -> 200
  carol_member(non-admin, team member) write     -> 404
  carol_member(non-admin, team member) download  -> 200
  carol_member(non-admin, team member) delete    -> 404

### HEAD（同脚本同夹具）
  carol_member(non-admin, team member) read      -> 200
  carol_member(non-admin, team member) write     -> 404
  carol_member(non-admin, team member) download  -> 200
  carol_member(non-admin, team member) delete    -> 404
```

⇒ 非 admin 团队成员的 write/delete 在 v0.28.0 与 HEAD **完全相同（404/404）**，零变化。
源码直读亦吻合：v0.28.0 的 `update_entry` 只有 `is_admin or owner_id == current_user_id`
一条放行条件（`git show v0.28.0:backend/peekview/services/entry_service.py:803-809`），
`is_team_member` 从未进入任何写/删放行谓词（v0.28.0 全仓 `git grep is_team_member` 仅 5 处，
全部在 read 路径：`api/entries.py:251`、`api/files.py:493`、`entry_service.py:437`、`star_service.py:371`、`can_read_entry`）。

**那 P1 表四的「200」从哪来？** 来自探针夹具的**第一个用户自动成为 admin** 这个副作用。
`scripts/probe-runtime-baseline.py` 把「A 用户」记为 `probe-owner` 并以其 token 做 `valid_jwt` 列，
而 `probe-owner` 是全脚本第一个注册的用户 ⇒ 自动 `is_admin=1`。实测该探针的 DB：

```
v0.28.0 探针 DB：users = (1,'probe-owner',1), (2,'probe-other',0), (3,'probe-admin',1)
teams = (1,'probe-team-alpha',2)          # team 属主是 probe-other
entry team 行： owner_id=2(probe-other), team_id=1, is_public=0
```

即「A（probe-owner）」是 **admin**、非 owner、非成员 ⇒ 那格的 200 是 **admin 旁路**，
不是团队授权结论。同一脚本 v0.28.0 实跑输出：

```
### v0.28.0 探针 team 行（脚本自带夹具，A=自动 admin）
team valid_jwt  read 200 | write 200 | download 200 | delete 200
### 同一脚本 HEAD 实跑（--phase post）
team valid_jwt  read 200 | write 404 | download 200 | delete 404
```

⇒ **P1 表四该行的「200」是把 admin 旁路误读为团队成员授权**。主 Agent 在
`P1-requirements.md:162` 的说明里写「为何改期望值而非改代码……改期望值是把基线写对，不改变任何运行时行为」
——**这个判断对「非 admin 成员」成立**（确实是记错），但主 Agent 当时用来反驳的实测仍是同一个
admin 身份的 A，所以「200→404 无行为变化」的结论**只在非 admin 成员这一子集上被证实**。

### 1.3 但存在一处**真实的** 200→404 破坏性变更，且当前 CHANGELOG / upgrading.md 均未覆盖

同一组实测（admin 不是该 team 成员，目标是 bob 的 team entry）：

```
### v0.28.0
users: [(1, 'admin_x', 1), (2, 'bob_owner', 0), (3, 'carol_member', 0)]
create team entry: 201
  admin_x read    -> 200
  admin_x write   -> 200
  admin_x delete  -> 200
  # 对照：admin 访问他人「非 team」私有 entry
  admin_x read    -> 200
  admin_x write   -> 200

### HEAD
  admin_x read    -> 404
  admin_x write   -> 404
  admin_x delete  -> 404
  # 对照：非 team 私有 entry 的 admin 特权保留
  admin_x read    -> 200
  admin_x write   -> 200
```

`?share=` 通道同源（`P2-design.md:286` R11 预言的那条）：

```
### v0.28.0（bob 建 team entry + owner 建 share token）
share create by owner: 201
admin  ?share= read -> 200
member ?share= read -> 200
anon   ?share= read -> 200

### HEAD
share create by owner: 201
admin  ?share= read -> 404     ← 变更
member ?share= read -> 200
anon   ?share= read -> 200
```

**这是产品语义的实质收窄**：`admin` 对「别人团队的 team entry」从完全特权变为完全无权
（读/写/删/share 四条路径同时翻转为 404），只有 `team_id IS NULL` 的资源保留 admin 特权。
它是 **P2/BDD-32 的明确要求**（`P1-requirements.md:547-551` BDD-32；
`P2-design.md:1330` 的现状/新模型对照表；`:286` R11），并且已在 P4 落地时**翻转了既有测试断言**：

```
backend/tests/test_share_team.py
-# BDD-11: owner + admin 可建 team entry share；token 可读
+# BDD-11: owner 可建 team entry share；非成员 admin 返 404（Q16/BDD-32）；token 可读
-        assert admin_share.status_code == 201, f"admin share create failed: {admin_share.text}"
+        assert admin_share.status_code == 404, (
+            "non-member admin share create must 404 (Q16/BDD-32), "
```

`git diff --stat v0.28.0..HEAD --diff-filter=M -- backend/tests/` 实测只有 5 个既有测试文件被改：
`test_datetime_naive_compat.py` / `test_entry_service.py` / `test_fts_content.py` /
`test_share_team.py` / `test_t082_dedup.py`，其中 admin 语义翻转**只有 `test_share_team.py` 一处**
（`git diff … | grep -E "^[-+].*(admin|is_admin)"` 仅命中该 hunk）。

### 1.4 为什么仍判 **minor** 而不是 major

本项目 `0.x` 阶段的实际约定是「破坏性变更走 minor，并在 CHANGELOG 用 `### ⚠️ Breaking Change` 显式标注」，
有直接先例可查：

```
$ grep -n "Breaking Change" CHANGELOG.md | head -3
68:### ⚠️ Breaking Change      ← 位于 [0.27.0] 段内
1508:### ⚠️ Breaking Change
$ for t in v0.26.1 v0.27.0; do git show $t:VERSIONS.json; done
v0.26.1: {"peekview": "0.26.1", ...}
v0.27.0: {"peekview": "0.27.0", ...}      ← 破坏性变更以 minor 发布
$ awk 'NR<85 && /^## |^### /{print NR": "$0}' docs/process/upgrading.md | tail -3
17: ### 破坏性变更：API / CLI --json 的 datetime 字段补 `Z`
70: ## v0.21.0 → v0.22.0（2026-09-03，team 可见性）
```

v0.27.0（datetime 补 `Z`，会让 `datetime.fromisoformat()` 使用者报错）就是 minor + Breaking Change 节
+ `docs/process/upgrading.md` 迁移节，三者同时存在。故本任务按同一约定应为 **minor**，
**前提是把那处 admin 收窄按同样规格披露**——而现状缺这一步。

### 1.5 ⛔ BLOCKER 级缺漏（P8 不代改，交主 Agent 裁决，因为它需要写 CHANGELOG/docs）

`[P8_BLOCKER: RESOLVED 2026-11-30 —— 主 Agent 已直接处置]` 原报告：发布说明漏报 admin 对 team entry 的权限收窄
（200→404，四条路径 + `?share=`）。**已修**：
① `CHANGELOG.md` 的变更行改为明确点名受体「非成员 **admin**」并链接升级指南；
② `docs/process/upgrading.md` 新增 `## v0.28.0 → v0.29.0（非成员 admin 不再绕过团队资源可见性；MCP 可用 OAuth 接入）`
   一节，含受影响路径表（read/write/download/delete/?share= 五条 200→404）、不受影响面（团队成员、非团队私有 entry 的 admin 特权）、
   改动理由与「依赖 admin 跨团队读取」的迁移建议。

三条实测锚点说明这不是「措辞偏好」而是**会影响用户升级决策的漏报**：

1. **CHANGELOG `[Unreleased]` 全文无 admin/破坏性字样**：
   ```
   $ sed -n '/^## \[Unreleased\]/,/^## \[0.28.0\]/p' CHANGELOG.md | grep -nE "admin|管理员|Breaking"
   6:…（仅 OAuth「管理员客户端管理」这条功能，非权限收窄）
   20:…（仅「管理员客户端端点此前不限流」，非权限收窄）
   ```
   `[Unreleased]` 的「变更」区只有两条：`ApiKey.scopes` 可空列、私有 entry 404 语义统一。
   `grep -c "Breaking" <(sed -n '/^## \[Unreleased\]/,/^## \[0.28.0\]/p' CHANGELOG.md)` = 0。

2. **CHANGELOG 现有那条的归因不准**：
   ```
   - 私有 entry 对非 owner 的访问语义统一为 **404**（防 slug 枚举），与既有 `local_path` /
     团队资源一致；此前 team 域部分路径返回 200（TPV0107）
   ```
   按 §1.2 实测，「此前 team 域返回 200」的受体是 **admin**，不是普通团队成员。
   写成「team 域部分路径」会让普通用户误以为自己的写权限被动过（实际没有），
   同时让真正受影响的 admin 用户读不到自己会失去权限。

3. **`docs/process/upgrading.md` 未追加本任务章节**：
   ```
   $ git diff --stat v0.28.0..HEAD -- CHANGELOG.md docs/process/upgrading.md \
       docs/architecture/authz-model.md docs/process/oauth-deployment.md
    docs/architecture/authz-model.md    | 190 ++++++
    docs/process/oauth-deployment.md    | 228 ++++++
    2 files changed, 418 insertions(+)
   ```
   ⇒ 两份新文档都写了，**唯一没动的是升级指南**；而项目 AGENTS.md 明确要求
   「升级指南（`docs/process/upgrading.md`）：破坏性变更 / 升级顺序，按版本追加」。
   现有内容止于 `v0.21.0 → v0.22.0`（`wc -l` = 93 行）。

> 附一条同源的**非阻断**观察：`docs/process/oauth-deployment.md:36` 已自陈「AS 签名密钥默认回落会话
> JWT 密钥」并给出隔离建议，属已文档化的已知取舍（见 §5 债务第 4 条），不构成漏报。

---

## 2. 逐包发布检查命令（实际输出）

**先答 dispatch-context 的未验证断言 2：Makefile 有没有 bump 的 dry-run / check target？**
有等价物，没有「dry-run bump」，但有一条 `ship` 的只检测分支：

```
$ grep -nE "^[a-zA-Z0-9_.-]+:" Makefile | grep -iE "bump|version|ship|check|publish"
212:verify-local: build-fast test-quick check-version check-changelog
224:check-version:
229:check-changelog:
257:bump-version:
307:bump-mcp-version:
353:ship:
478:pre-publish-quick: dev check-version check-changelog test-quick verify-wheel
491:pre-publish: clean build dev check-version check-changelog test verify-wheel
503:publish:
825:pre-publish-npm: test-mcp-unit
830:publish-npm-dry:
835:publish-npm:
```

- `bump-version` / `bump-mcp-version` **无** dry-run 参数（`NEW_VERSION` 为空即打 usage 并 exit 1，
  给了版本号就直接 `sync_versions.py --bump-*` 改文件 + `git add -A` + `git commit` + `git tag`——
  **P8 禁用**）；
- 真正的「只检查不修改」入口是 `check-version`（= `python3 scripts/sync_versions.py --check`）、
  `check-changelog`、`ship DRY=1`、`publish-npm-dry`、`verify-wheel`。以下全部用它们。

### 2.1 `peekview`（版本槽 0.28.0）

| # | 命令 | exit | 实际输出（节选，逐字） |
|---|---|---|---|
| 1 | `timeout 180s make check-version` | **0** | 见下 |
| 2 | `timeout 120s make check-changelog` | **0** | `✓ CHANGELOG.md contains peekview v0.28.0 and mcp v0.12.0` |
| 3 | `timeout 180s make verify-wheel` | **0** | 见下（**注意这是假绿**，见 §2.3） |
| 4 | `timeout 120s make ship DRY=1` | **0** | 见下（判定两包均需 bump） |
| 5 | `timeout 120s python3 …/check-changelog.py TPV0107` | **1** | 见 §2.4（**真实红灯**） |

```
$ timeout 180s make check-version
→ Checking version consistency...
====================================================
  版本同步  [检查模式]
  peekview: v0.28.0    mcp_server: v0.12.0
====================================================

── 源码文件 ──

── 文档文件 ──

── CHANGELOG ──

✅ 所有文件版本同步完成
[exit: 0]
```

```
$ timeout 180s make verify-wheel
→ Verifying wheel contents...
Checking: peekview-0.28.0-py3-none-any.whl
  Found 403 static files
  index.html references 1 JS files
  All referenced JS/CSS files exist in wheel
Wheel verification passed
[exit: 0]
```

```
$ timeout 120s make ship DRY=1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 ship — 按改动自动选择发布渠道
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  peekview  上一个 tag: v0.28.0  → 有改动，需发布
  mcp-server 上一个 tag: mcp-v0.12.0 → 有改动，需发布

[DRY] 将执行：
  · bump-version → push v 格式 tag → CI publish.yml → PyPI
  · bump-mcp-version → push mcp-v 格式 tag → CI publish-npm.yml → npm
[exit: 0]
```

版本槽落点逐个直读（`scripts/sync_versions.py:44-49` 的 4 处：3 处 → peekview，1 处 → mcp_server）：

```
$ python3 -c "import json;print(json.load(open('VERSIONS.json')))"
{'peekview': '0.28.0', 'mcp_server': '0.12.0'}
$ grep -n "^version" backend/pyproject.toml
7:version = "0.28.0"
$ grep -n "__version__" backend/peekview/__init__.py | head -2
3:__version__ = "0.28.0"
$ node -p "require('./frontend-v3/package.json').version"
0.28.0
$ node -p "require('./packages/mcp-server/package.json').version"
0.12.0
```

### 2.2 `mcp_server`（版本槽 0.12.0）

| # | 命令 | exit | 实际输出 |
|---|---|---|---|
| 1 | `timeout 180s make check-version` | **0** | 同上（一条命令覆盖两产品） |
| 2 | `timeout 180s make publish-npm-dry` | **2** | 打包与元数据全绿，**末尾 `npm error You cannot publish over the previously published versions: 0.12.0.`** |
| 3 | `timeout 180s npm pack --dry-run` | **0** | 95 files / 74.5 kB（干净通过，用于隔离上一条的失败归因） |

```
$ timeout 180s make publish-npm-dry
npm notice name: @peekview/mcp-server
npm notice version: 0.12.0
npm notice filename: peekview-mcp-server-0.12.0.tgz
npm notice package size: 74.5 kB
npm notice unpacked size: 327.3 kB
npm notice shasum: 8b6515d84a35cc6d238108093148f6c63b8d88d0
npm notice integrity: sha512-MQdZ6XAqsan0k[...]Lny4wWSnIws6Q==
npm notice total files: 95
npm notice
npm error You cannot publish over the previously published versions: 0.12.0.
npm error A complete log of this run can be found in: /home/kity/.npm/_logs/2026-11-30T17_47_38_917Z-debug-0.log
make: *** [Makefile:832：publish-npm-dry] 错误 1
[exit: 2]
```

**归因（实测，不是猜测）**：`0.12.0` 已发布于 npm registry，`--dry-run` 仍会向 registry 取版本做
overwrite 校验，故这是**「版本号尚未 bump」的预期症状**，不是打包/元数据缺陷。两条独立证据：

```
$ timeout 60s npm view @peekview/mcp-server version time.modified
version = '0.12.0'
time.modified = '2026-09-03T01:13:56.793Z'      ← registry 上已有 0.12.0

$ cd packages/mcp-server && timeout 180s npm pack --dry-run
… npm notice total files: 95
peekview-mcp-server-0.12.0.tgz                   ← 打包本身 exit 0
[exit: 0]
```

⇒ **bump 到 0.13.0 后 `make publish-npm-dry` 应转绿**；P8 不 bump，故本项记为
「打包面通过 / 版本号未 bump 导致 overwrite 拒绝」，不是失败项。同一逻辑适用于 PyPI：
`0.28.0` 已发布（`https://pypi.org/pypi/peekview/json` → `latest: 0.28.0`、`has 0.28.0: True`），
故 `make publish` 亦会在 twine 阶段因 `File already exists` 失败——**这是「还没 bump」，不是缺陷**。
（P8 禁跑 `make publish`，未实跑，此处为同一机制的同源推断并已标注为推断。）

### 2.3 ⚠️ `make verify-wheel` 的 exit 0 是**假绿**（P8 新发现，建议登记）

`backend/dist/peekview-0.28.0-py3-none-any.whl` 是 **2026-11-26 11:11** 构建的旧产物：

```
$ ls -l --time-style=long-iso backend/dist/*.whl
-rw-r--r-- 1 kity kity 6794094 2026-11-26 11:11 backend/dist/peekview-0.28.0-py3-none-any.whl
$ git log -1 --format=%ci 1b308d6d          # 本任务立项提交
2026-11-29 03:14:35 +0800
$ python3 -c "
import zipfile
z=zipfile.ZipFile('backend/dist/peekview-0.28.0-py3-none-any.whl'); n=z.namelist()
print('has oauth/store.py (本任务新增):', any('oauth/store.py' in x for x in n))
print('has security/access_decision.py:', any('access_decision.py' in x for x in n))"
has oauth/store.py (本任务新增): False
has security/access_decision.py: False
```

⇒ wheel 内**不含本任务的任何新模块**，但 `verify-wheel` 仍 exit 0——因为
`backend/scripts/verify_wheel.py` 只校验「static 文件存在 + index.html 引用的 JS/CSS 在包内」，
不校验 wheel 与当前源码/版本是否同源。P8 只读纪律下我**不重建**（`make build-backend` 会写
`backend/dist/`）；`make publish` 与 CI 的发布链路都会先 `build-fast` 重建，故**不影响最终发布物**，
但它意味着「verify-wheel 绿 ⇒ wheel 可用」这个直觉在本仓不成立。建议作为 DEBT（见 §5 第 6 条）。

### 2.4 ⛔ 真实红灯：`check-changelog.py TPV0107` exit 1（CHANGELOG 载体不满足 P8 判据）

P8 卡片的 gate 判据是「CHANGELOG `[Unreleased]` 含本任务 task_id——载体 `check-changelog.py <task_id>`」。
实跑**失败**：

```
$ timeout 120s python3 /home/kity/.agate/v0.83.4/agate/scripts/check-changelog.py TPV0107
GATE CHANGELOG: [Unreleased] 区域未找到 TPV0107（或 TPV0107）
[exit: 1]
```

但条目**明明在**（提取器 exit 0、内容完整、命中 7 次）：

```
$ CHANGELOG_FILE=CHANGELOG.md python3 …/agate-changelog-unreleased.py | wc -l
24
$ sed -n '/^## \[Unreleased\]/,/^## \[0.28.0\]/p' CHANGELOG.md | grep -c "TPV0107"
7
$ sed -n '/^## \[Unreleased\]/,/^## \[0.28.0\]/p' CHANGELOG.md | grep -o "TPV0107." | sort | uniq -c
      7 TPV0107）           ← 全部紧跟「全角右括号」
$ sed -n '/^## \[Unreleased\]/,/^## \[0.28.0\]/p' CHANGELOG.md | grep -nE "TPV0107( |:|,|-|$)"
（无输出，exit 1）
```

**根因**：`check-changelog.py` 的词边界正则只允许 ASCII 分隔符——

```python
if re.search(rf"(^|[^0-9]){re.escape(task_id)}( |:|$|,|-)", unreleased, flags=re.M):
```

而本项目 CHANGELOG 的既定体例是 `（TPV0104）` / `（TPV0107）` 全角括号收尾
（`[0.28.0]` 段里 `TPV0104）` 出现 **18 次**，同体例）。⇒ **凡本项目任务，这条判据恒为红**，
与条目是否真的写入无关。这是**协议侧工具缺口**，不是本任务的产出缺陷（载体内容齐备）。

**影响面实读**：`pre-commit-gate.py:1086` 只在 `phase == "P8"` 调它，且**失败仅告警不中止**
（`sys.stderr.write(f"GATE CHANGELOG: 警告 — [Unreleased] 未记录 {task_id}\n")`），
所以它不会卡住 P8 提交，但会让 P8 的「CHANGELOG 含 task_id」判据**永久失真为 WARNING**。
`check-gate.py:2330` 亦已注明该要求由 `check-changelog.py` 承担 ⇒ 该判据实际处于「纸面存在、
实则恒红被降级为告警」的状态。建议作为**协议类**债务登记（§5 第 5 条），并给主 Agent 两个可选动作：
① 把 CHANGELOG 里**至少一处**改成半角收尾（如 `(TPV0107)`），使判据转绿且不改项目体例的主体；
② 上报 agate 修正则（加入 `）` / `(` / `)` 等边界）。

---

## 3. CHANGELOG `[Unreleased]` 条目确认

已由主 Agent 写好，我只核对**首行与字数结构**（不代改）：

```
$ sed -n 8,11p CHANGELOG.md
## [Unreleased]

### 新增

- **统一访问认证与 MCP 授权体系（TPV0107）**：把原先分散在 `api/*` 与 `services/*` 的权限
  判断收敛为一套四层合取式决策——L1 身份 → L2 凭证与授权域 → L3 用户资源权限 → L4 资源规则，
  `backend/peekview/security/access_decision.py` 的 `decide()` 是唯一出口。三个不变量由测试守护：
  I1（scope 不能提权，取交集而非并集）、I2（缺省拒绝，空 scope 不等于全权）、I3（L4 不被 L2 短路，
  L4 内零 `is_admin`）
```

结构与条数（提取器实跑，`[Unreleased]` 区共 24 行）：

| 小节 | 条数 | 首条 task_id 载体 |
|---|---|---|
| `### 新增` | 5 | `统一访问认证与 MCP 授权体系（TPV0107）` |
| `### 变更` | 2 | `ApiKey` 新增可空列 `scopes`…（TPV0107） |
| `### 修复` | 4 | 授权层级旁路…（TPV0107） |

✅ **载体齐备**（含 task_id、覆盖四包改动面）；❌ **载体判据红**（见 §2.4，根因在协议正则）；
⛔ **缺 Breaking Change 节**（见 §1.5）。

---

## 4. 各 package 的 `bump_type` 与依据

| package | 版本槽 | 当前 → 意图 | bump_type | 依据（实测） |
|---|---|---|---|---|
| `peekview` | `VERSIONS.json:peekview` | 0.28.0 → 0.29.0 | **minor** | 新增 OAuth AS + 四层授权 + `ApiKey.scopes`；`make ship DRY=1` 实测「有改动，需发布」（`git diff --quiet v0.28.0..HEAD -- backend/ …` 非零） |
| `mcp_server` | `VERSIONS.json:mcp_server` | 0.12.0 → 0.13.0 | **minor** | 新增 `at_` 凭证 + OAuth provider + introspect 接入（`packages/mcp-server/src/{credential,oauth-provider}.ts` 新增）；`make ship DRY=1` 实测「有改动，需发布」（`git diff --quiet mcp-v0.12.0..HEAD -- packages/mcp-server/` 非零） |
| `frontend-v3` | 随 peekview（`sync_versions.py:44-49` 的槽指向 peekview 版本） | 0.28.0 跟随 | **minor（跟随）** | `frontend-v3/package.json` 实测 `0.28.0`，与 `VERSIONS.json:peekview` 一致；无独立发布物 |
| `docs` | 无槽 | — | **无 bump** | `sync_versions.py` 的 4 个槽不含 docs；两份新文档随代码库交付 |

**`bump_type` 汇总 = minor**（与 P2 `packages` 声明一致；P7 §3.2 的实测推导同结论）。
**但见 §1.5**：minor 的成立依赖「admin 收窄按 Breaking Change 披露」，当前缺失 ⇒ 主 Agent 须先补 CHANGELOG + upgrading.md，再执行 bump。

版本槽数字不动是刻意的：P8 **不 bump**（`bump-version` / `bump-mcp-version` 会 `git commit` + `git tag`，
由主 Agent 在 gate 通过后单独处理）。

---

## 5. 债务清单核对（`debt_check`）

**登记簿现状（实测）**：

```
$ wc -l agate-workspace/debt/tech-debt.md
629 agate-workspace/debt/tech-debt.md
$ grep -c "^id: DEBT" agate-workspace/debt/tech-debt.md
22
$ grep -n "TPV0107" agate-workspace/debt/tech-debt.md
（无输出）
$ ls -l --time-style=long-iso agate-workspace/debt/tech-debt.md
-rw-rw-r-- 1 kity kity 54505 2026-11-26 16:05 …   ← 早于本任务立项 2026-11-29
```

⇒ **登记簿内零条 TPV0107 条目**。⚠️ 而 `known-failures.md` 第 4/5/7 条写着「P7 登记 DEBT」
（`known-failures.md:26` 等），与实测不符——`P7-consistency.md` 全文关于 DEBT 只有一处
（`:660` 的 F8 待办），并无「登记 DEBT」的动作记录。故此处按**未登记**如实记，不采信该转述。

按 `tech-debt.md` 开头的**三分法判据**（①威胁验收声明为真 ②未来变更更贵/更险 ③都不影响则不登记）
逐条裁决 5 个候选 + 我新发现的 1 条：

| # | 候选 | 是否本任务引入 | 我的实测锚点 | 三分法裁决 |
|---|---|---|---|---|
| 1 | `allow_local` 旁路（未认证可删任意 entry） | **否**（既有；P1 Q15 主 Agent 裁决不纳入，`orchestrator-log.md:54`） | HEAD 源码 `entry_service.py:1134-1136` 的 `if allow_local: return self.delete_entry_by_api_key(slug)` 仍在 L4 之前早退；本任务探针 48 格中 `none × delete = 200` 仍成立（v0.28.0 与 HEAD 均为 200） | **登记（②，high）**——「统一授权判定」的验收声明是「`decide()` 是唯一出口」，而该旁路绕开 `decide()` 直接删库；不登记会让后来者以为出口已唯一 |
| 2 | `add_dirs` 根目录未做 allowlist | **否**（`git diff --stat v0.28.0..HEAD -- backend/peekview/services/file_service.py backend/peekview/storage.py` 为空 ⇒ 本任务零改动） | 实跑：`POST /api/v1/entries` 带 `add_dirs=[{path: /tmp/adddirs-src}]`（在 allowlist 之外）→ **201，但 files 数 = 0** | **登记（②，low）**——`scan_directory` 的 `root = Path(dir_path).resolve()` 未校验，逐叶子才 `validate_local_path`；故零内容泄漏但返回 201 空 entry（静默失败） |
| 3 | share 链接对已归档 entry 仍返回正文 | **否** | 实跑：v0.28.0 与 HEAD **同为 200**（先建私有 entry → 建 share → 直接改 DB 为 `ARCHIVED` → 匿名 `?share=` 读 → 200）。注意：**新建** share 对归档 entry 是拒的（`share_service.py:105-106` → 400 `Cannot create share for archived entry`），敞口只在「归档前已签发的 share」 | **登记（②，medium）**——撤销路径不存在（归档不 revoke 既有 share） |
| 4 | AS 签名密钥默认回落会话 JWT 密钥 | **否**（但与本任务新增面直接相关） | 源码 `oauth/store.py:136-148` `get_oauth_signing_secret` 无独立值即 `_load_or_generate_secret_key(auth_secret)`；已文档化 `docs/process/oauth-deployment.md:36` 含缓解建议 | **登记（②，low）+ 已文档化**——不威胁验收（`at_` 仍有库状态 + scope 三层交集），但一次 `.secret_key` 泄露同时打穿两面 |
| 5 | `SettingsView` 移动端「用户管理」标题重复 | **否** | v0.28.0 已是同一体例：`git show v0.28.0:frontend-v3/src/views/SettingsView.vue` 有 `mobile-section-title">用户管理`，同版本 `UserManagerTab.vue:4` 有 `page-title">用户管理` ⇒ 逐字同构 | **不登记（③）**——纯视觉重复、零功能影响、未来变更成本不变。`known-failures.md:26` 已留痕即可 |
| 6 | **（P8 新发现）`make verify-wheel` 对陈旧 wheel 仍 exit 0** | **否**（既有工具缺陷，本任务才暴露） | 见 §2.3：wheel 构建于 2026-11-26、不含 `oauth/store.py` / `security/access_decision.py`，`verify-wheel` 仍 exit 0 | **登记（②，low）**——「verify-wheel 绿」被当作「wheel 可用」的判据，会在 P8 误放行；本任务未受影响（发布链路先 `build-fast`） |
| 7 | **（P8 新发现）`check-changelog.py` 对全角括号 task_id 恒红** | **否**（协议侧） | 见 §2.4：`（TPV0107）` ×7 / `（TPV0104）` ×18 均不匹配 `( |\||:|\||$|,|-)` 边界 | **登记（协议类，medium）**——P8 的「CHANGELOG 含 task_id」判据实际恒红并被降级为 WARNING，等于该判据长期失效 |

**`debt_check` 结论**：`registered_in_registry: none`；建议新增 **6 条**（#1–#4 + #6 + #7），
**不登记 1 条**（#5，③出口）。登记簿文件我**未写入**（只读纪律：除本文件外禁写），
候选条目 id 应自 `DEBT0023` 起（现存至 `DEBT0022`，`grep -n "^id: DEBT" … | tail -1` 实测 `607:id: DEBT0022`）。

---

## 6. 临时资源清单（releaser → 主 Agent 交接）

### 6.1 残留进程（**实跑时发现仍在跑，属本任务遗留，需主 Agent 处置**）

```
$ ps aux | grep -E "peekview|uvicorn|node .*mcp" | grep -v grep
kity     169     … /home/kity/.local/share/pipx/venvs/peekview/bin/python …/peekview serve   ← 生产 pipx 服务，勿动
kity     326     … node …/peekview-mcp serve                                                 ← 生产 MCP，勿动
kity   2982399   … /home/kity/oclab/peekview/backend/.venv/bin/python -m uvicorn peekview.main:get_app --host 127.0.0.1 --port 8888 --factory
kity   2998680   … node dist/index.js serve
$ ss -ltn | grep -E ":8888|:8899"
LISTEN 127.0.0.1:8888
LISTEN 0.0.0.0:8899
$ ls -l /proc/2982399/cwd    # → /home/kity/oclab/peekview/backend
$ ls -l /proc/2998680/cwd    # → /home/kity/oclab/peekview/packages/mcp-server
$ tr '\0' '\n' < /proc/2998680/environ | grep -E "MCP_PORT|MCP_OAUTH|PEEKVIEW_URL"
MCP_PORT=8899
PEEKVIEW_URL=http://127.0.0.1:8888
PEEKVIEW_PUBLIC_URL=http://127.0.0.1:8888
MCP_OAUTH_ENABLED=true
MCP_OAUTH_CLIENT_ID=mcp
MCP_OAUTH_ISSUER_URL=http://127.0.0.1:8888
```

⇒ **需停**：`:8888` 的 debug backend（PID 2982399，cwd = 本仓 `backend/`）与 `:8899` 的
MCP OAuth E2E 实例（PID 2998680，cwd = 本仓 `packages/mcp-server/`，即 BDD-36 的 `node dist/index.js serve`）。
**勿动** PID 169（pipx 生产 `:8080`）与 PID 326（生产 MCP）。
`/proc/2998680/environ` 内含明文 `PEEKVIEW_API_KEY=pv_…` 与 `MCP_OAUTH_REFRESH_TOKEN=rt_…`——
**仅存在于进程环境**，未落任何待提交文件，但停止进程即消除。

> ⚠️ **`check-gate.py P8` 已对本目录报 WARNING（实测，已确认）**：
> ```
> GATE P8 WARNING: .agate-tmp/ 内有 333 个文件名匹配**测试收集模式**
> （如 t070-cli-config-verify.test.ts）——该目录在项目树内，会被测试框架默认 include 扫到，
> 静默抬高基线。请改用不含 spec/test 的文件名（仅扫了前 2000 个文件，未扫全）。
> GATE P8: 脚本化检查通过。
> [exit: 2]
> ```
> 我以同款判据独立复算（`fnmatch` 遍历，上限 2000）：`scanned: 2000 truncated: True hits: 333` —— 与 gate 数字逐字吻合。
> 命中样本：`.agate-tmp/p4-eng-r5/mutM5/tests/*.test.ts`、`.agate-tmp/p4-eng-r3/probe_mock_fidelity.test.ts`、
> `.agate-tmp/p4-eng-r3/backend-probe/test_probe_introspect.py`、`.agate-tmp/p4-eng-r4/{mutM2..M5,}/zz_probe_seq.test.ts`。
> **两条 WARNING 里只有这一条触发**（另一条「未被 gitignore 忽略」未报，因为 `.gitignore:105` 已覆盖）⇒
> 建议 READY 时**直接整体删除 `.agate-tmp/`**（839M），既清凭证面又消掉该 WARNING；这些是 P4 变异测试的
> `mutM*` 副本，无保留价值。

### 6.2 临时数据（本任务产生）

| 路径 | 大小 | gitignore | 处置 |
|---|---|---|---|
| `.agate-tmp/`（79 个顶层条目，含 `p4-eng-r3` 612M / `judge` 108M / `p4-eng-r5` 61M 等） | **839M** | ✅ `.gitignore:105 .agate-tmp/`，`git check-ignore -v .agate-tmp` → 命中 | 内部含 **145 个 `*.db`**（探针 DB，其中 14 个含 token 形态串，见 6.4）；建议整体删除 |
| `/tmp/peekview-debug/`（主 debug 数据，含 `.pid`/`.log`） | 5.0M | 在仓外（`.gitignore:86 /tmp/` 只管仓内） | `make debug-stop` 会清 |
| `/tmp/mcp-e2e`、`/tmp/mcp-e2e-home` | 8K / 12K | 仓外 | 可删 |
| `/tmp/peekview-debug-8890.log`、`.pid` | — | 仓外 | 多实例（TPV0092）残留，可删 |
| `/tmp/tpv0107-probe`、`-gb1p0mv9`、`-h54a156z` | 24K/312K/312K | 仓外 | 本任务 BDD 探针产物，可删 |
| `/tmp/tpv0107.orig.ts` | 36K | 仓外 | P4 变异测试的原始副本，可删 |

### 6.3 本 P8 子 Agent 自己新建的临时物（**主 Agent 可直接删**）

为独立核验 §1.2/§1.3，我新建了以下 13 个 `/tmp` 路径（**全部在仓外，未写入仓库任何位置**）。
按只读纪律与 AGENTS.md 第 5 条（删除需许可），我**未自行删除**，仅登记待处置：

```
/tmp/tpv0107-baseline-check/     # v0.28.0 源码树（git archive）+ 探针输出
/tmp/tpv0107-head-probe/         # HEAD 探针输出
/tmp/team-probe-v028/  /tmp/team-probe-head/     # 非 admin 成员探针 DB
/tmp/admin-probe-v028/  /tmp/admin-probe-head/   # admin 探针 DB
/tmp/sq-v028/  /tmp/sq-head/                     # ?share= 通道探针 DB
/tmp/archived-share-probe/  /tmp/archived-share-probe2/  /tmp/archived-share-v028/
/tmp/adddirs-probe-data/  /tmp/adddirs-src/
```
另建后**已删除**的两个 git worktree：`/tmp/wt-e776bd3b`、`/tmp/wt-v0280`
（`git worktree remove --force` 已执行，`git worktree list` 现仅剩主工作树一条，无残留登记）。

### 6.4 凭证面自查（RM-AG0077⑤）

`git status --porcelain -uall`（本阶段前基线）**只有 3 项**，无临时目录、无 `.env`、无 token 文件：

```
$ git status --porcelain -uall
 M CHANGELOG.md
 M agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/gate-events.jsonl
?? agate-workspace/tasks/TPV0107-unified-auth-mcp-authorization/P8-dispatch-context-implementer.md
```

`.agate-tmp/` 内 token 形态串扫描（前 3000 个文件）：14 个命中，**全部是探针 `*.db` 与
`p4-eng-r5/scope-matrix-r5.json`**，即在被忽略目录内 ⇒ 不会进 git。**但若主 Agent 用
`git add -A`/`-f` 或有脚本强制纳入，风险成立**——建议 READY 前直接删 `.agate-tmp/`（839M）。

### 6.5 开发安装 / 系统环境

**无**。全程只读 + `backend/.venv/bin/python` 与 `node`；未 `pip install -e`、未 `npm link`、
未动 pipx、未写 `~/.peekview/`。`[PROD_NOT_TOUCHED]` 成立（生产 `:8080` 与 `~/.peekview/` 零接触；
所有探针均显式 `PEEKVIEW_DEBUG_MODE=1` + `PEEKVIEW_STORAGE__DATA_DIR` 指向 `/tmp`）。

---

## 7. READY 前置自查

| 前置 | 状态 | 实测依据 |
|---|---|---|
| 交付物齐备 | ✅ | 本文件 + CHANGELOG `[Unreleased]`（新增 5 / 变更 2 / 修复 4）+ `docs/architecture/authz-model.md`（190 行）+ `docs/process/oauth-deployment.md`（228 行） |
| CHANGELOG `[Unreleased]` 含 task_id | ⚠️ **载体齐备、判据红** | 内容侧 7 处 `（TPV0107）`；判据侧 `check-changelog.py TPV0107` → **exit 1**（全角括号正则缺口，§2.4） |
| `bump_type` 意图 | ✅ | `minor`（§1、§4）；两产品均需 bump（`make ship DRY=1` 实测） |
| 逐包交付检查 | ✅（1 项预期红） | `check-version`=0、`check-changelog`=0、`verify-wheel`=0（假绿，§2.3）、`ship DRY=1`=0、`npm pack --dry-run`=0；`publish-npm-dry`=2（版本未 bump 的预期症状，§2.2） |
| **CI 全绿口径** | ⛔ **未满足（如实）** | **本任务全程本地验证，从未跑过 GitHub Actions**：`git rev-list --count origin/main..HEAD` = **8**，8 个 TPV0107 提交**全部未 push**；`origin/main` = `e776bd3b`，是 push 过的最后一个提交。其 CI 结论为 **failure**（28 例红，全在 `tests/test_content_negotiation.py`）——**该失败与 TPV0107 无关**：① 该测试文件 `git diff --stat v0.28.0..HEAD -- backend/tests/test_content_negotiation.py` 为空（本任务零改动）；② 在 `v0.28.0` 的干净 worktree 上同一组用例同样 28 红；③ 根因是 CI 不构建前端（`backend/peekview/static/` 被 `.gitignore:25` 忽略、`frontend-v3/dist/` 未入库），SPA catch-all 缺 `index.html` ⇒ 页面路由 404。本机主 checkout 有构建产物，故 33 passed。⇒ **修正后的「CI 全绿」口径 = 本地全绿 + CI 不可判定**；push + 首次真 CI 必须由主 Agent 在 READY 前完成并复核 |
| 债务清单 | ✅ | `debt_check` 已写（§5）；登记簿零改动（只读纪律） |
| 生产环境无残留 | ✅ | `[PROD_NOT_TOUCHED]`；无 `[PROD_TOUCHED]` 标记；生产 DB/API 零写入 |
| 复盘触发 | 待主 Agent 判定 | 本任务 45 BDD / 4 包 / 高风险，且出现「基线误读为 admin 旁路」这类机制缺口，建议触发 `retrospective.md` |

**结论：READY 不具备**。三项须主 Agent 先处置：① §1.5 的 Breaking Change 披露（CHANGELOG + upgrading.md）；
② §6.1 的两个残留进程停止 + §6.2 `.agate-tmp/`（839M）清理；③ push 后跑真 CI，用其结果替换本文件的
「CI 不可判定」。§2.4 的全角括号判据缺口，建议同步上报 agate。

---

## 8. Lessons Learned

| 类别 | 教训 | 来源 | 日期 |
|---|---|---|---|
| 测试/探针 | **「第一个注册用户自动成为 admin」会让权限矩阵的基线探针系统性失真**。P1 的 48 格矩阵用「第一个注册用户」充当 `valid_jwt` 列，该用户实际是 admin，于是 `team × valid_jwt × write/delete` 记录成 200（admin 旁路），到 P2 才被当成「文档与实测不符」改了两次基线。修法：权限矩阵探针必须**显式声明每个夹具用户的 `is_admin`**，且 admin 与「普通成员」必须是**不同**用户（本次核验脚本先注册 `adminholder` 隔离 admin 位）。 | TPV0107 | 2026-11-30 |
| 流程 | **`[BASELINE_CHANGE]` 必须区分「记错了」「行为变了」两种情形，且两种的披露义务不同**。前者只需改基线（无发布说明义务），后者必须进 CHANGELOG `### ⚠️ Breaking Change` + `upgrading.md`。本任务把「非 admin 成员记错」与「admin 权限真收窄」混在同一条 `[BASELINE_CHANGE]` 说明里，结论「不改变任何运行时行为」掩盖了后者的破坏性，导致 P8 才发现发布说明漏报。判据：改基线前先跑**新旧两版代码同夹具对照**，矩阵每格标注「该格受体是否 admin」。 | TPV0107 | 2026-11-30 |
| 协议/工具 | **判据脚本的「通过」可能只是正则没匹配上本项目的书写体例**。`check-changelog.py` 只认 ASCII 边界，而本项目 CHANGELOG 一律用 `（TPVxxxx）` 全角收尾 ⇒ 该判据在本仓恒红，且因 `pre-commit-gate` 只降级为 WARNING 而长期无人发现「判据已失效」。同类风险：任何 `grep`/正则型 gate 在落地时，都应以**本仓真实产出**跑一次正例（应绿）+ 反例（应红），否则「恒红被静音」与「恒绿被误解」等价。 | TPV0107 | 2026-11-30 |

---

## 主 Agent 的 P8 处置记录（2026-11-30）

releaser 报的三项待办已全部处置：

### ① Breaking Change 披露缺口 —— 已补齐

| 文件 | 改动 |
|---|---|
| `CHANGELOG.md` `[Unreleased]` / 变更 | 原写「team 域部分路径返回 200」**模糊了受体**；改为明确「非成员 **admin** 对团队 entry 的 read / write / download / delete 与 `?share=` 令牌读取由 200 改为 404」，并链接升级指南（TPV0107） |
| `docs/process/upgrading.md` | 新增 `## v0.28.0 → v0.29.0（非成员 admin 不再绕过团队资源可见性；MCP 可用 OAuth 接入）`：含五条路径的 200→404 对照表、**不受影响面**（团队成员含非 owner 成员、admin 对非团队私有 entry、admin 经 `?share=` 读非团队 entry）、改动理由（L4 不再有 admin 旁路）、以及依赖该行为的部署的迁移建议 |

> 依据 `docs/process/upgrading.md` 自身的规则：破坏性变更写这里，**不写** `[Unreleased]`（bump 时会错位）。`[Unreleased]` 只留一句变更摘要并指向本文档。

### ② 临时资源残留 —— 按用户决定「保留现状，只做登记」

| 项 | 实测 | 处置 |
|---|---|---|
| `.agate-tmp/` | 839 MB / 53,996 文件；其中 14 个文件含已失效的 `pv_` / `rt_` 测试令牌 | **保留**（用户 2026-11-30 明确选择）。已被 `.gitignore:105` 覆盖，不入库；P8 gate 的「文件名匹配测试收集模式」WARNING 因此保留 |
| `:8888` debug backend（PID 2982399） | 本任务残留，cwd = `backend/` | **已停止**（`kill` 后确认退出） |
| `:8899` MCP OAuth E2E（PID 2998680） | 本任务残留，environ 含明文 `PEEKVIEW_API_KEY` / `MCP_OAUTH_REFRESH_TOKEN`（未落盘） | **已停止**（进程退出即消除该内存中的令牌） |
| 生产服务（PID 169 pipx / 326 npm） | 非本任务进程 | **未触碰**（实测仍在运行） |
| `/tmp/{peekview-debug,mcp-e2e*,tpv0107-*}` | 仓外临时目录 | 保留（不影响仓库与 P8 判据） |

### ③ 债务登记 —— 已新增 6 条（DEBT0023–DEBT0028）

`agate-workspace/debt/tech-debt.md` 从 22 条增至 **28 条**。新增条目：

| ID | 优先级 | 内容 |
|---|---|---|
| DEBT0023 | **high** | `allow_local` 旁路使 `decide()` 并非 delete 路径唯一出口（匿名可删任意 entry）；Q15 已裁决不在本任务修，但应在 `authz-model.md` 标注该例外 |
| DEBT0024 | low | `add_dirs` 根目录不做 allowlist 校验（越界目录返 201 空 entry，零内容泄漏） |
| DEBT0025 | medium | 已归档 entry 的既有 share 链接仍返回正文（与 `api/files.py` 硬编码 `status="active"` 同源） |
| DEBT0026 | low | AS 签名密钥默认回落会话 JWT 密钥（已文档化，建议生产默认独立） |
| DEBT0027 | low | `make verify-wheel` 假绿：只验 static，不验 wheel 与源码同源 |
| DEBT0028 | medium | `check-changelog.py` 的 task_id 正则只认 ASCII 边界，而本仓用全角括号 ⇒ 该判据对本仓任务恒红（工具侧问题） |

> 未登记项：`SettingsView` 移动端「用户管理」标题重复——实测 `v0.28.0` 逐字同构，属既有 UI 瑕疵，已记于 `known-failures.md` #7。

### ④ CI 状态 —— **已全绿**（2026-12-01 更新，推翻本节初版结论）

**初版结论（已过时）**：本任务全程本地验证、未 push，CI 不可判定；并称 `origin/main` 的既有 28 例红「与 TPV0107 无关、根因是 CI 不构建前端」。

**push 后实测（run `46572413318`，commit `65d02a41`）**：

| Job | 结果 |
|---|---|
| Backend Tests (pytest) | ✅ **1287 passed / 3 skipped** |
| MCP Server Tests (vitest) | ✅ 332 passed / 6 skipped |
| Frontend Build & Type Check | ✅ |
| Doc & Version Consistency | ✅ |

**首轮 CI 确实红了 32 例**（run `46570920402`），且**不止** 28 例、也不止一个文件：
`test_content_negotiation`(28) + `test_diagram_config`(7) + `test_cli_teams`(5) + `test_entry_lifecycle`(2) + `test_utc_serialization`(1) + `test_admin_backup`(1)。

**根因（已闭环验证）**：`backend/peekview/static/` 被 `.gitignore:25` 忽略、`frontend-v3/dist/` 也不入库 ⇒ 干净检出里两者都不存在 ⇒ SPA catch-all 找不到 `index.html` ⇒ 404。CI 的 Backend job 从不构建前端，而本地因为有构建产物所以一直全绿。
- 验证：移走 `static/` 与 `dist/` ⇒ `test_content_negotiation` 立即 **33 failed**；恢复后 ⇒ **33 passed**。
- 修法：Backend job 在跑 pytest 前 `npm ci && npm run build`，并断言 `dist/index.html` 存在（commit `65d02a41`）。

> **这条是本任务最有价值的 CI 发现**：一个长期存在、本地永远看不见的红灯，被「push 一次」暴露出来。

### ④-初版（保留为当时记录）CI 状态 —— 当时不可判定

- 本任务**全程本地验证**，从未触发 GitHub Actions。
- `git rev-list --count origin/main..HEAD` 显示本任务 8 个提交**全部未 push**。
- `origin/main` 的既有 CI 为 failure（28 例红，全在 `tests/test_content_negotiation.py`），**与 TPV0107 无关**：该文件本任务零改动、在 `v0.28.0` 干净 worktree 上同样红、根因是 CI 不构建前端（`static/` 被 gitignore、`frontend-v3/dist/` 未入库 ⇒ SPA catch-all 缺 index.html）。

⇒ **本任务可交付但不可自行宣告 READY**；READY 需在 push 后由真实 CI 判定。
