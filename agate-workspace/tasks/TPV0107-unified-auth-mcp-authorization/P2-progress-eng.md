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

# P2-progress-eng (plan-eng-review 工程经理评审)

## [start] 2026-11-29 06:31 读派发单 + 角色定义
- 已读 `plan-eng-review.md`（角色定义）/ `P2-dispatch-context-plan-eng-review.md`（A–H 八项 + 未验证断言 5 条）/ 项目 `AGENTS.md` / `agents/project.md`
- 立场：工程经理——架构与执行锁定，问"怎么做才不会后悔"

## [FINDING-VERSION] 评审期间文件仍在变动（协作问题，已报主 Agent）
- 06:30 读到 865 行 / 83073 B
- 06:33 → 846 行 / 88689 B（内容重排）
- 06:34 → 847 行 / 90499 B / md5 `6c68e90f`（存快照 `.agate-tmp/p2-eng-review/snapshot/`）
- 06:40 定稿 → **869 行 / 93576 B / md5 `aacb42be2e95983b0b9383e15b73a480`**
- 处置：向 lead 报告；最终结论一律基于定稿 `aacb42be`，并在产出里显式写指纹

## [verify] 5 条 gate 命令亲跑（全 exit 0）
- `make test-quick` → 1223 passed / 3 skipped / 36.7s
- `make lint` → All checks passed
- `make test-frontend` → 1531 passed / 4 skipped
- `make test-mcp-unit` → exit 0
- `make typecheck` → type check passed
- `P5_e2e` 未跑（`:8888` 不在线）；已核 `run-e2e-tests.sh:78` 支持 `E2E_SPEC`、`:92` 支持 `E2E_TIMEOUT`、Makefile `debug-test` 存在 ⇒ 形态可执行

## [verify] 独立复核设计的依赖事实（不信自述）
- `app.openapi()` = **58 项**（与 Q13 一致）；8 组归组加总 11+10+3+2+2+16+14 = **58** ✓
- authlib 1.9.10 wheel 解包：无 `starlette_oauth2`/`fastapi_oauth2`；flask 165 行 / requests.py 57 行 / django 122 行；`rfc6749/authorization_server.py` flask/django 命中 0 ✓
- MCP SDK 1.29.0：`mcpAuthRouter` 等 4 导出、`router.js:97/99` 内置两 `.well-known`、`OAuthServerProvider` 完整、`client/auth.d.ts` 有 `OAuthClientProvider` ✓ ⇒ 设计对 P0/P1 的口径修正成立
- L4 散写行号逐条核对：entry_service 8 处 + share 3 处 + team 1 + apikey 1 + entries 1 = **全部命中**，行号不是编的
- `_is_global_api_key_auth` = 6 消费点 ✓；`get_current_user(request)` 直接调用 = 1 处（`files.py:473`）✓
- `can_read_entry` 生产消费点 = 1 处（`:441`）✓

## [FINDING] `[SCOPE+]` 撤回 —— 我独立复核**成立**
- 实测 `entry_service.py`（1455 行）：`:993 if allow_local` → 在 `:1010/1015/1017` 三处 L4 检查**之前**
- `api/entries.py:478` `allow_local = no_server_auth and current_user is None`（在 `global_key_auth` 为假的 else 分支内，逐行读过）
- ⇒ 保留 `:993` 即行为不变 ⇒ delete 列 3 格保持 200 ⇒ **BDD-2 与 L4 统一化不冲突，P1 无需改动**
- 设计 §7.1:671-681 的实测用例（把三 L4 换成无条件拒绝、保留 `:993`，测 ③ 仍真删 / ④ 被拒）方法正确——测控制流顺序而非推演
- **但发现文本残留**：§1.2 line 146 仍写"届时旁路效果会被自然收敛"，与 Q15:516 / §7.1 矛盾（architect 自认"两处矛盾"，实际漏改第三处）→ N1

## [FINDING-BLOCKER] B1 `scopes` 的 NULL 语义 Q4 ↔ I2 直接矛盾
- 判定侧（§1.1:80 / Q16:540 / §7.3:710）：`scopes is None → False`（I2）
- 存储侧（§1.1:111 / Q4:306 / Q11:422）：`ApiKey.scopes NULL = 全权 = 现行为`
- `ADD COLUMN scopes TEXT DEFAULT NULL` ⇒ 存量 pv_ 的 scopes 就是 NULL ⇒ 按判定侧**全部失权** ⇒ 违 BDD-38 / BDD-11
- 且全文**未定义** `SESSION_JWT` / `MASTER_KEY` 的 scopes 来源（grep 确认无交集）
- 根因：未区分「该凭证类型不需要 scope」与「scope 信息缺失」，两者都落成 `None`

## [FINDING-BLOCKER] B2 `UserPermission` 形式化把普通用户判成无权（最严重）
- §2 Q16:538：`UserPermission = user is not None ∧ is_active ∧ is_admin ∨ (anonymous ∧ 允许匿名)`
- 普通已认证用户（is_active=True, is_admin=False）⇒ 两分支都 False ⇒ **恒 False**
- 而 `decide = L3 ∧ L2 ∧ L4`（合取）⇒ 普通用户所有操作恒 False
- 逐字实现设计 `:534-545` 跑 7 个 P1 硬性场景（`.agate-tmp/p2-eng-review/probe/l3_sim2.py`）：**1/7 符合，6 处相悖**
  - BDD-2 表四 owner 读自己私有 = 200 → False ✗
  - BDD-13 普通用户 `/auth/me` = 200 → False ✗
  - BDD-2 成员读 team entry = 200 → False ✗
  - **设计 :564 自称"admin 读任意私有仍 200" → False ✗（自相矛盾）**
  - owner 写自己 entry → False ✗
  - pv_ 读私有（与 B1 耦合）→ False ✗
  - SHARE_TOKEN 读私有 → True ✓
- 加剧：同一文档 §1.1:79 给了**第二个**不同的 `user_permission`（`is_active AND (is_admin OR is_public)`），与 `:538` 既不同也不等价 ⇒ P4 无法判定实现哪个；且违反 BDD-3「四层各有且仅有一个验证位置」
- 后果：P4 照此实现，`make test-quick` 1223 用例大面积红，BDD-2/7/13/30 全 FAIL
- 修法：L3 = 「活跃账户」能力门槛（`user is not None ∧ is_active`），资源规则归 L4、scope 归 L2；删除 :79 第二版

## [FINDING-BLOCKER] B3 `b5` 的 `tests_filter` 指向不存在的文件
- `b5-converge-files-share` filter 含 `tests/test_files_api.py` —— **该文件不存在**
- 实测：`pytest tests/test_files_api.py ... -q` → `ERROR: file or directory not found`，**exit 4**
- 真实文件是 `test_file_service.py` / `test_entry_file_order.py`（同目录 `ls` 确认）
- 同类于派发单点名的 T075 教训（`python` 不存在 → exit 127）：命令形态看似合法实际不可执行
- 后果：b5 无论实现对错都 exit 4 ⇒ 批级门禁失效；且 exit 4（用法错）易被误判为"实现有 bug"

## [verify] dispatch_plan 14 批结构核对
- `mode: static-batch` / `parallel_limit: 14` / 实际 14 批 ⇒ 批数 ≤ limit ✓
- **单批 `output` 全部 ≤3 文件**（脚本解析：最大 3，最小 1）✓
- `complexity` 与改动量匹配（b4 entry 域 2 文件含 4 类判定 = high；b10 main.py 单文件 = medium）✓
- 判据一 Tracer Bullet：b4 首提交为端到端最小打通（私有 slug 三态）✓
- 判据二 Vertical Slice：多数批 id 回答"交付了什么能力"；b9/b10 属技术层切但 §8:743 已写明理由（每批 ≤3 文件）⇒ P2 卡只要求写明理由，已做 ✓
- 判据三 Fitness：`test_tpv0107_fitness.py` 落 P5 ✓
- 问题：b4/b5 共享 `test_share_team.py`、b4/b6 共享 `test_team_visibility.py` → N2

## [FINDING] BDD 覆盖 41/45，缺 BDD-1/4/9/14
- 脚本解析确认 4 条零命中
- BDD-1（基线脚本）/ BDD-14（disable 回归护栏）：不算缺陷（P1 已交付脚本；`:79`/`:538` 含 is_active）
- **BDD-4（六元关系四问）**：接近缺陷——只在 `authz-model.md` 交付内容里提"六元关系"，未给四问答案
- **BDD-9（无效 OAuth token 不静默降级）**：是缺陷——设计只按 `at_` 前缀识别，**未定义签名/exp/aud/iss 四项校验落点**
- ⇒ 设计 §0 宣称"45 条 BDD 逐条挂编号"不完全准确

## [verdict] rejected — 阻塞 3（B1/B2/B3）+ 非阻塞 4（N1–N4）
- 确认通过：Q1–Q16 **16/16 全部裁决**（Q14/Q16 两个已知冲突点都被正面处理，非含糊）；D1 三含义逐条满足；D4 真从 58×6×风险表推出；gate_commands 全 Makefile target 无 `&&`；UI 节完整；候选方案 B 是真方案、C 排除成立
- 产出：`P2-review-eng.md`（frontmatter status: rejected / agent: plan-eng-review / check-frontmatter exit 0 / 无行首 PASS-FAIL）

## [ENV] [PROD_NOT_TOUCHED]
- 全部实测在 `.agate-tmp/p2-eng-review/`（含 snapshot / probe / whl）+ 只读测试内完成
- 未触碰 `:8080` / `~/.peekview/` / pipx
