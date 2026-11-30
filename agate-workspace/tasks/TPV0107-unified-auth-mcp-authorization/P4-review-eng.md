---
phase: P4
task_id: TPV0107
type: review
parent: P4-implementation.md
trace_id: TPV0107-P4-review-eng-r5-20261129
status: approved
created: '2026-11-30'
agent: review
reviewer_role: review
prod_touched: false
---

# P4-review-eng（终审 r5）— 独立工程评审（TPV0107 统一认证与 MCP 授权）

> `[PROD_NOT_TOUCHED]` 本轮全程只读：未执行任何 git 写操作，未编辑任何源码/测试，唯一写操作是本文件。
> 全部变异在 `cp -r` 副本 `.agate-tmp/p4-eng-r5/{mcp,mutM1..mutM17,be}`
> （`.gitignore:105` 已忽略，`git check-ignore` 实测确认）。
> 真实仓库受审文件 md5 前后两次核对一致：`client.ts` `28bf0df4…`、`server.ts` `843ce7ce…`、
> `index.ts` `5d8574e5…`、`tpv0107_oauth.test.ts` `04533f9c…`、`test_tpv0107_csrf.py` `5d784e42…`、
> `credential_limit.py` `761352ef…`、`oauth-deployment.md` `d6157b9c…`。
> 真后端探针跑在隔离实例 `127.0.0.1:8993`（显式 data_dir/db_path + 独立 issuer），
> 未触碰 `:8080`/`:8888`/`~/.peekview/`。

**结论：`status: approved` —— 上轮 3 个 BLOCKER（6/7/8）全部判 CLOSED，无新增阻塞。**
余下 1 项同族门禁盲区（业务端点仍是 last-wins 标量）判 **WARNING**，修法已实证可闭合，建议 P7 顺手带上。

---

## 0. 评审方法（可复核）

| 手段 | 命令/做法 | 结果 |
|---|---|---|
| MCP 单测（真仓库） | `cd packages/mcp-server && npm run test:unit` | **332 passed / 6 skipped（26 个文件通过 + 1 skip），exit 0**，含 `tpv0107_oauth.test.ts`（22 用例） |
| 交付 MCP spec | `npx vitest run tests/tpv0107_oauth.test.ts` | **22 passed**（上轮 21，新增 BDD-34-4） |
| 后端全量 | `cd backend && .venv/bin/python -m pytest tests/` | **1287 passed / 3 skipped，0 failed，exit 0** |
| 后端 lint | `.venv/bin/ruff check peekview tests` | `All checks passed!` |
| MCP typecheck | `npx tsc --noEmit` | exit 0 |
| **真后端 scope 矩阵** | 隔离 `:8993` 六种 key × 真实 `at_` token | §1 |
| **真后端端到端** | 真实 `src/` 经真 Express，零 msw，7 场景，记录**全部**出站 fetch | §4 |
| 变异测试 | 副本内 M1–M17（含"静默旁路前后序"、"忠实 mock"、"删 500 分支"、"守卫挪位"、双层防御拆解） | §2、§3、§5 |

**方法论沿用 r4 结论**：同一 `client_id` 重复 `authorize` 会吊销先前 grant，本轮每条场景用
**独立 client**（`mcpr5-n1..n7` + `mcpr5-bob`），并先跑 SANITY（6 条入站 token 逐一自省
`active=true`）确认没有假阴性（我实测 6/6 均 `active=true user=alice`）。

---

## 1. ✅ BLOCKER-6 判 CLOSED —— 文档表述与实测一致，且新测试真的钉住了"只读 ⇒ 403"

### 1.1 我独立复现的 scope 矩阵（真后端 `:8993`，真实签发的 `at_` 在 body）

| `pv_` key scopes | 自省结果 | 与文档 `:143` 表述 |
|---|---|---|
| `["read"]`（**正是上轮文档"建议"的配置**） | **403** `Credential scope does not permit this operation` | ✅ 一致 |
| `["read","write"]` | **403** | ✅ 一致 |
| `["read","write","share"]` | **403** | ✅ 一致 |
| `["read","write","delete"]` | **403** | ✅ 一致 |
| `["read","write","share","delete"]`（显式全量） | **200** `active:true user_id:1 alice` | ✅ 一致 |
| 省略 `scopes`（`NULL`，legacy 全权） | **200** `active:true` | ⚠️ 文档未点明（见 WARNING-2） |

根因与文档表述吻合（源码直读 `security/credential_limit.py:93-95`）：`forbidden` 语义下
`API_KEY` 要求 `normalize_scopes(credential) == ALL_SCOPES`，而 `normalize_scopes` 对
`raw_scopes is None` 返回 `ALL_SCOPES`——所以"显式四 scope"与"不传 scopes"等价放行。

### 1.2 文档现在是对的

`docs/process/oauth-deployment.md:141-144` 已改为「**必须**具备全部四个粗粒度 scope」，
逐条列出上表四个 403 组合 + 只有全量才 200，并明确警告「勿按"最小权限"直觉收敛这把 key」。
上轮那句自相矛盾的"建议只读"已消失。**文档与实测一致，上轮的"照文档做 ⇒ OAuth 路径整体不可用"已消除。**

### 1.3 端到端反向验证（文档配错真的会坏，所以这条警告有实质）

真后端 + 真代码，MCP 配 `apiKey=只读 pv_`：

```
P4_readonly_pvkey | status=401 | authMe=[] | introspectN=1
  caller = Bearer pv_IHmdDvXndBq4YD…（只读 key）→ 403
  body   = {"token":"at_…jti=w7dPbMoc7XmjdRXtdWBrFg"}   ← 入站 token 在 body，未作 Bearer
```

⇒ 警告文案"配成限权 key ⇒ 所有客户端 token 静默 401"**实测成立**，文档现在是在讲真话。

### 1.4 新增后端测试确实钉住了这条（我做反向变异验证）

`test_oauth_introspect_requires_full_scope_api_key`（`test_tpv0107_csrf.py:528-575`）：
只读 key ⇒ 断言 403；全权 key ⇒ 断言 200 且 `active:false`。

**反向变异**（副本 `be/`，把 `forbidden` 分支的 `== ALL_SCOPES` 改成 `is not None`，即"任何 key 都放行"）：

```
FAILED tests/test_tpv0107_csrf.py::test_oauth_introspect_requires_full_scope_api_key
  AssertionError: a read-only API key must NOT be able to call introspection (got 200: {...})
  assert 200 == 403
```

⇒ **不是空转测试**：一旦后端放松 scope 约束，这条测试立即转红。BLOCKER-6 两侧（文档 + 测试）都闭合。

---

## 2. ✅ BLOCKER-8 判 CLOSED —— 全序列断言真的闭合了 M2/M3

`capturedMeAuths: string[]` + `expect(capturedMeAuths).not.toContain(…)`（`:353-359, :411`；
`:453-456, :464`）。我在副本里**自己重做**了变异（不采信他人报告）：

| # | 变异（副本内，真实仓库零改动） | 交付 22 用例 | 失败用例 |
|---|---|---|---|
| — | 基线 | **22 passed** | — |
| **M1** | `client.ts:377` 改回 `fetchUserMe(incomingOAuthToken)` | **12 failed / 10 passed** ✅ | 含 BDD-34-1/34-2 |
| **M2（前置）** | 自省**之前**静默追加 `await this.fetchUserMe(incoming).catch(()=>null)` | **2 failed / 20 passed** ✅ | BDD-34-1、BDD-34-2 |
| **M2b（后置，即主 Agent 报的形态）** | 自省**之后**静默追加同一行 | **2 failed / 20 passed** ✅ | BDD-34-1、BDD-34-2 |
| **M3** | M1 + `/auth/me` mock 改忠实（接受真实 `at_`） | **3 failed / 19 passed** ✅ | B1-2、BDD-34-1、BDD-34-2 |
| **M4** | 自省调用方改回 `grant.accessToken` | **12 failed / 10 passed** ✅ | — |

断言失败现场（M2，BDD-34-2）：

```
AssertionError: expected [ …(2) ] to not include 'Bearer at_client_incoming_token'
 ❯ tests/tpv0107_oauth.test.ts:464  expect(capturedMeAuths).not.toContain(...)
```

⇒ 上轮"泄漏发生在第一次、断言检查第二次"的 last-wins 漏洞**确实闭合**：M2 与 M3 无论
旁路发生在自省前还是自省后都转红，M2/M3/M1/M4 四个方向无退化。

**补充（我新加的两条防御纵深变异，结论：设计是双层的）**：

| # | 变异 | 结果 | 说明 |
|---|---|---|---|
| **M13** | 只拆第二层（`resolveOutboundToken` 的 `at_` 换下游） | 22 passed | 第一层（`server.ts:148 userToken: downstreamToken`）仍在挡，属**防御纵深**而非漏检 |
| **M14** | 两层同时拆（`server.ts` 传 `classified.token` + `resolveOutboundToken` 直通） | **2 failed / 20 passed** ✅ | BDD-34-1、BDD-34-3 抓住 |

⇒ 业务端点的 passthrough 守护对**真实回归路径**（改回传客户端 token）有效。

---

## 3. ✅ BLOCKER-7 判 CLOSED —— loud failure 从 503 改成 500，且新测试非空转

### 3.1 真后端实测（不配 `PEEKVIEW_API_KEY`，OAuth 模式）

```
P5_no_pvkey | status=500 | introspectN=0 | callOrder=[]
  body.error = "MCP OAuth misconfigured: OAuth mode requires PEEKVIEW_API_KEY (a pv_ key)
                to introspect client tokens; the introspection endpoint rejects OAuth tokens as callers"
  server log = {"level":50,"err":"OAuth mode requires PEEKVIEW_API_KEY …",
                "msg":"MCP OAuth misconfigured: missing introspection key"}
```

⇒ **不再是 503 `PeekView unreachable`**（不再把配置缺失说成后端宕机）；文案直指缺哪一项；
`callOrder=[]` + `introspectN=0` ⇒ **一次下游请求都没发**（没有为无效配置换取，也没有白跑自省）。

### 3.2 三条变异证明 BDD-34-4 不是空转

| # | 变异 | 结果 |
|---|---|---|
| **M5** | 删掉 `client.ts:361-368` 的 `if (!this.apiKey) throw` 守卫 | **1 failed** ✅（BDD-34-4） |
| **M6** | 删掉 `server.ts` 里 `PEEKVIEW_API_KEY` ⇒ 500 的分支（退回一刀切 503） | **1 failed** ✅（BDD-34-4） |
| **M15** | 守卫整体挪到 `getDownstreamGrant()` **之后**（先换取再抛错） | **1 failed** ✅（`expected 1 to be +0`，即 `exchangeCount` 断言生效） |

⇒ 上轮"删掉守卫 21 个测试全绿"的形态已不复现：三处相关缺陷各被一条断言分别钉住
（守卫存在性、500 分类、换取次数为 0）。**BLOCKER-7 的核心目标达成。**

---

## 4. ✅ 真后端端到端复验（关键判据全部成立）

真实 `src/` 代码经真 Express 服务 + 真 AS 签发（零 msw），`:8993`：

| # | 场景 | HTTP | `/auth/me` 全序列 | 入站 token 出现在 `/auth/me` 的次数 |
|---|---|---|---|---|
| **P1** | 合法真实客户端 `at_` + 全权 `pv_` | **200** ✅ | `[下游 token]` | **0** ✅ |
| **P2** | 伪造 `at_`（从未签发） | **401** ✅ | `[]`（一次都没发） | 0 |
| **P3** | 跨用户（bob 真 token vs alice 的 MCP grant） | **401** | `[下游 token]` | 0 |
| **P4** | 只读 `pv_` key（文档旧建议的配置） | 401 | `[]` | 0 |
| **P5** | 不配 `PEEKVIEW_API_KEY` | **500** | `[]` | 0 |
| **P6** | 篡改签名 | **401** | `[]` | 0 |
| **P7** | `tools/call list_entries`（合法入站） | **200** + 真实数据 | `[下游 token]` | 0 |

**判定：`P1=200` / `P2=401` / `distinguishable=true`** —— BDD-1 的守护不再空转。

**jti 逐一比对（避免"随便测了个 token"）**：出站凭证的 `jti` 与入站 `jti` 全部不同
（P1 入站 `JAfuS0g2…` vs 出站 `_WGoakZS…`；P7 入站 `ZtrZLYhB…` vs 出站 `7TCbBYvE…`），
且 P7 的业务端点 `GET /api/v1/entries` 与 `/auth/me` 用**同一枚**下游 token（`jti` 相同）。

**全场景汇总：`/auth/me` 序列中入站 token 出现次数 = 0；`inboundSentAsBearerAnywhere = false`（7/7 场景）。**

---

## 5. ⚠️ WARNING / OBS（非阻塞，但请 P7 处理前三项）

### WARNING-1（同族门禁盲区，修法已实证）—— 业务端点仍用 last-wins 标量

BDD-34-1 的 `capturedEntriesAuth`（`:354, :368-369, :412-413`）与 BDD-34-3 的
`capturedRawAuth`（`:470, :475-476, :520-521`）**仍是末次覆盖的标量**。`/auth/me` 已改数组，
业务端点没改，形成同一风险的**不对称覆盖**。

我用忠实 mock（真实后端对合法 `at_` 确实返 200，我在 `:8993` 实测：
`inbound_at -> 200 {"items":[]}`、`forged -> 401`）+ 在自省前**静默追加**一次
`fetch(/api/v1/entries, Bearer 入站token)`：

```
mutM16（标量，忠实 mock）  ENTRIES_AUTH_SEEN Bearer at_client_incoming_token
                          INJECTED_ENTRIES_PASSTHROUGH 200     ← 真实发生了一次成功透传
                          ENTRIES_AUTH_SEEN Bearer at_downstream_api_token
                          → Tests 1 passed   ❌ 漏检
mutM17（同上 + 本轮建议改数组）
                          → Tests 1 failed，expected [ …(2) ] to not include 'Bearer at_client_incoming_token'  ✅ 闭合
mutM12（标量，交付现有 mock）→ 1 passed ❌    mutM12fix（数组）→ 1 failed ✅
```

**为什么会漏**：现有 mock 对入站 token 返 401（`tpv0107_oauth.test.ts:369-371, 476-478`），
与真后端行为不符；而标量只记住最后一次（下游 token），于是"首次透传"被掩盖。

**修法（6 行，已实证闭合，建议 P7 一并落地）**：

```ts
// BDD-34-1（:354 / :368-369 / :412-413）
const capturedEntriesAuths: string[] = [];
capturedEntriesAuths.push(req.headers.get('Authorization') ?? '(none)');
expect(capturedEntriesAuths).not.toContain(`Bearer ${CLIENT_OAUTH_TOKEN}`);
expect(capturedEntriesAuths.at(-1)).toBe(`Bearer ${DOWNSTREAM_API_TOKEN}`);
// BDD-34-3 的 capturedRawAuth 同改
```

并顺手把两处 mock 的分支改成**忠实**（合法 `at_` ⇒ 200），否则新断言仍只能在"真发生透传时"
靠 `not.toContain` 抓到——恰好也够用，但忠实 mock 更能防止未来假绿。

> 定级理由：**交付代码本身不泄漏**（§4 真实后端实测 0 次），真实回归路径（M1/M4/M14）也都被抓；
> 这是"附加型静默调用"的单点盲区，属门禁硬化而非功能缺陷，故不阻断本轮。

### WARNING-2 —— 文档漏了"不传 scopes 的 legacy key 也满足全权限"

`:141` 说"必须具备全部四个粗粒度 scope"，而实测 **省略 `scopes`（`NULL`）同样 200**
（`normalize_scopes` 对 `None` 返回 `ALL_SCOPES`）。新测试的"全权"用例走的正是这条 legacy 路径
（`json={"name": "full"}`，`test_tpv0107_csrf.py:563-575`），**显式四 scope 的 key 反而没被测试覆盖**
（我实测也是 200）。建议：文档补一句"（或创建时不指定 scopes，等价全权）"，测试补一条显式四 scope 断言。

### WARNING-3 —— `:133` 的"启动后会立即报错"与实现不符（上轮 BLOCKER-7 子项未改）

我实测（隔离 HOME，`MCP_OAUTH_ENABLED=true` 且**不配** `PEEKVIEW_API_KEY`）：

```
$ tsx src/index.ts serve --port 34568
✓ MCP Server running on http://127.0.0.1:34568      ← 启动成功，没有任何报错
```

`src/index.ts:59-106` 的 `serve` 链路**没有** `oauthEnabled && !apiKey` 的启动校验
（`grep` 仅命中 `config/merge.ts` 解析与 `cli/config.ts:483` 的 `⚠️ api_key 未配置`，都不 fail）。
`:140` 的"首个请求时抛错"是对的，`:133` 的"启动后会**立即报错**"仍是错的。
建议：① 改 `:133` 措辞为"首个请求时返回 500 `MCP OAuth misconfigured`"；② 或补启动校验
（`config.oauthEnabled && !config.apiKey` ⇒ `console.error` + `process.exit(1)`，与 `:104` 风格一致）。
排障表（§6）建议补一行"`/mcp` 返回 500 且提示 `PEEKVIEW_API_KEY`"。
> 定级理由：失败已 loud 且指向正确配置，不再与"后端宕机"混淆，故不阻断。

### OBS-18 —— 后端 `forbidden` 语义下"自省要求全权限 key"仍是过度授权

承 OBS-15。自省是纯读操作，却要求调用方持 `ALL_SCOPES`；文档只能"警告别收敛"。
建议后续给独立 `introspect` scope——属后端权限模型变更，不属本轮范围。

### OBS-19（承 r3/r4，仍未闭合）

`rate_limit.py:127` 的 `_oauth_introspect_limit_provider` 仍硬编码 `return "120/minute"` 无 setter；
`wellknown.py:8-10` 过期 docstring、`client_registration` dead switch 待 P7。

---

## 6. 终局判定

| # | 项 | 状态 | 证据 |
|---|---|---|---|
| **BLOCKER-6** | **CLOSED** ✅ | 六种 key 实测矩阵与文档 `:141-144` 逐条一致；只读 ⇒ 403 有测试钉住，反向变异即转红（§1.4） |
| **BLOCKER-7** | **CLOSED** ✅ | 缺 key ⇒ **500** + 明确文案 + `exchangeCount=0`；M5/M6/M15 三种削弱各自转红（§3） |
| **BLOCKER-8** | **CLOSED** ✅ | `capturedMeAuths` 改全序列数组；M2（前/后序）、M3、M1、M4 全部转红（§2） |
| BDD-34 真后端 | **成立** ✅ | 合法 200 / 伪造 401 / 可区分；入站 token 在 `/auth/me` 全序列出现 **0** 次（§4） |
| 回归 | **全绿** ✅ | 后端 1287 passed / 3 skipped / 0 failed；MCP 单测 332 passed / 6 skipped；`ruff` + `tsc --noEmit` 均 exit 0 |
| WARNING-1 | 建议 P7 修 | 业务端点 last-wins 标量；修法已实证闭合（§5） |
| WARNING-2/3 | 建议 P7 修 | 文档两处精度/事实问题（§5） |

**通过理由**：上轮三条阻塞逐条落地且**都被独立实证**——文档不再把人带进"只读 scope"陷阱且警告
有真实后果支撑；`/auth/me` 的全序列断言让"静默附加旁路"（自省前/后两种序）与"忠实 mock"变异
一律转红；loud failure 从"伪装成后端宕机"变成指向配置的 500，且守卫/分类/换取次数三点各被一条
断言分别钉住。真后端端到端上，**合法 200 / 伪造 401 / 入站 token 出站 0 次**三条判据同时成立，
回归全绿。

余下三项非阻塞：一项同族门禁盲区（业务端点标量，交付代码实测不泄漏、真实回归路径仍能抓到）、
两项文档精度问题。三者修法都已给到可执行粒度，WARNING-1 的修法我已在副本里实证能闭合
（mutM17 转红），不构成发布阻塞。

---

## 附：本轮产物（全部在 `.agate-tmp/p4-eng-r5/`，已 gitignore）

| 文件 | 用途 |
|---|---|
| `mcp/probe_e2e_r5.ts` | 真后端 + 真 `src/`（零 msw）7 场景 + **全序列**出站记录 |
| `mint_scenarios_r5.py` / `probe_scope_r5.py` | 每场景独立 client 签发；六种 `pv_` key 的 scope 矩阵 |
| `run_backend_r5.py` + `data/` | 隔离后端 `:8993` |
| `mutM1..mutM17` | 17 份变异副本（转发/静默旁路前序后序/忠实 mock/删守卫/删 500 分支/守卫挪位/双层拆解/业务端点透传） |
| `scope-matrix-r5.json`、`probe-e2e-r5.json`、`tokens-fresh-r5.json` | 实测原始证据 |
| `summary.txt` | 变异结果一览 |
