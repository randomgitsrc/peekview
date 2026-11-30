---
phase: P4
task_id: TPV0107
type: review
parent: P4-implementation.md
trace_id: TPV0107-P4-review-cso-r3-20261129
status: approved
created: 2026-11-29
agent: cso
reviewer_role: cso
prod_touched: false
---

# P4-review-cso（r3 终局复审）— 独立安全审计：TPV0107 统一认证与 MCP 授权

> `[PROD_NOT_TOUCHED]` 全程只读：无任何 git 写操作，未编辑任何源码/测试。
> 唯一写入 = 本文件（正文 + frontmatter 经 `agate-md-field-set.py`）。
> 全部探针在 `.agate-tmp/p4-cso-r3/` 下用 `PeekConfig` + 临时 `data_dir`/`db_path` 的
> 隔离 `create_app` 实例运行（未启动 `:8080`、未触碰 `~/.peekview/peekview.db`）。

**结论：`status: approved` —— CRITICAL 0，HIGH 0。**

本轮为第 3 轮复审。上轮我判 `rejected`，唯一阻塞项是自己发现的 **high-3**（清理谓词按
`consumed_at` 删除，会抹掉所有用户未兑换的授权码）。本轮独立复验确认 **high-3 已真正闭合**，
medium-5 的三处改动也已落地并实测生效，全量回归 0 failed。**不再有 CRITICAL/HIGH，无新增阻塞。**

---

## 0. 本轮复审方法与可复核证据

| 手段 | 内容 |
|---|---|
| 源码直读 | `oauth/{store,csrf,server}.py`、`main.py:460-495`、`security/access_decision.py`、`scripts/dev-server.sh`、`docs/process/oauth-deployment.md`、`tests/test_tpv0107_csrf.py` |
| 新建探针（5 个，全部独立重写） | `probe_high3_closure.py`（A/B/C 三组）、`probe_high3_ab.py`（谓词 A/B + 有界性）、`probe_mutation.py`（**内存态变异**，不落盘改源码）、`probe_medium5.py`（env 覆盖链）、`probe_medium1.py`（medium-1 收窄复测）、`probe_boundedness.py` |
| 回归探针（复用 r2） | `probe_high1.py`、`probe_high2.py`、`probe_medium2.py`、`probe_medium4.py`、`probe_rl_gap.py`、`harness_s.py` |
| 门禁 | 后端全量 `pytest tests/` → **1285 passed, 3 skipped, 0 failed**（exit 0，133s） |

复跑方式（全部只读）：

```bash
cd /home/kity/oclab/peekview/backend
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_high3_closure.py   # A: 跨用户 code 存活 + B: 死行确被清
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_high3_ab.py        # 旧/新谓词 A/B + 有界性
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_mutation.py        # 变异验证（内存补丁，不改仓库）
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_medium5.py         # env 覆盖链 + E2E Origin
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_medium1.py         # medium-1 现状
timeout 180s .venv/bin/python ../.agate-tmp/p4-cso-r3/probe_boundedness.py     # medium-2 有界性
timeout 600s .venv/bin/python -m pytest tests/ -o addopts="" -q                 # 全量回归
```

---

## 1. high-3 —— ✅ **已真正闭合**（本轮独立复验，非沿用主 Agent 报告）

### 1.1 修法核实（源码直读）

`backend/peekview/oauth/store.py:491-512`，谓词已由 `consumed_at IS NOT NULL` 改为：

```python
session.exec(
    delete(OAuthConsentPending).where(
        (OAuthConsentPending.expires_at < now)
        | (OAuthConsentPending.code_used_at.is_not(None))
    )
)
```

语义检查：`save_authorization_code` 在批准时把 `expires_at` 推到 `now + AUTH_CODE_TTL_SECONDS(600)`、
`code_used_at` 保持 `NULL`；兑换时 `consume_authorization_code`（`store.py:752-760`）用
`code_used_at IS NULL` 做 CAS 置位。因此新谓词删的两类行恰好是「已过自身截止时间」与
「码已被兑换过一次」，与 `query_authorization_code` 的校验集（`store.py:722-731`：
`status=='approved' and code_used_at is None and expires_at > now`）**互补且无交集**——即
「能删的」与「能兑换的」不再重叠。这正是 high-3 要求的性质。

### 1.2 跨用户场景实测（受害者拿 code → 旁观者打开授权页 → 兑换）

```
PROBE A1-victim-code-issued PASS status=200 live=[1]
PROBE A2-planted          INFO rows=3 live=[1]          # 另植入 1 条已过期 + 1 条已兑换行
PROBE A3-bystander-opens-consent PASS 200
PROBE A4-live-code-survived-sweep PASS live_codes_after_bystander_consent_context=1
PROBE A5-victim-code-redeem-after-bystander PASS 200 {"token_type":"Bearer","access_token":"at_eyJ..."}
```

旁观者为**普通非管理员用户**（先由首个注册用户建 client，再注册旁观者），走的是产品正常路径
`GET /api/v1/oauth/consent-context`。上轮同一路径下 3/3 稳定失败（`invalid_grant`），本轮稳定 200。

### 1.3 清理仍能删除**真正**该删的行

```
PROBE B2-expired-row-gone  PASS expired_row=None        # expires_at < now 的 pending 行被清
PROBE B3-used-code-row-gone PASS used_code_row=None     # code_used_at 非空的已兑换行被清
PROBE C1-redeemed-row-swept-next-time PASS row=None     # 本次兑换掉的码，下一次请求即被清
```

即：**收窄不是「不删了」，而是「只删该死的那两类」**。medium-2 的原始目标（行数有界）仍达成：

```
PROBE BND1-verdict PASS rows=60 (rpm=60/1min => <=~60 存活 pending 行)
PROBE BND2-expiry-collapse PASS pre=60 post=1     # 强制过期后一次请求即收敛
```

> 方法学纠正（记录我自己的错）：我第一版有界性断言写成「同一轮内 6 次请求行数不得增长」，
> 得到假 FAIL。根因是 `CONSENT_PENDING_TTL_SECONDS=600`——pending 行在 TTL 内**本就该活着**，
> r2 的「不增长」是因为它把自己该留的行也删了。正确判据是「存活量被 TTL+限流封顶，且到期可收敛」，
> 上表即按此口径重测。

### 1.4 变异验证（我自己做的，不依赖主 Agent 的说法）

不能改仓库源码，故用**运行时 monkeypatch** 把 `create_pending_consent` 换回旧谓词，跑同一场景：

```
PROBE MUT-control-current-code PASS redeem=200
PROBE MUT-mutant-old-predicate PASS redeem=400 {"error":"invalid_grant","error_description":"Invalid 'code' in request."}
```

即：旧谓词 ⇒ 兑换 400（红灯会红）；现行代码 ⇒ 200（红灯会绿）。**新红灯确实有咬合力**。

配套红灯 `backend/tests/test_tpv0107_csrf.py:398` `test_bdd_42_pending_housedy_cleanup_must_not_drop_other_users_live_codes`
覆盖的正是「他人打开授权页后原 code 仍可兑换」，与我的 A1-A5 路径一致；`test_tpv0107_csrf.py`
单文件 **7 passed**。上轮「`OAuthConsentPending` 在 tpv0107 测试中 0 命中」的覆盖空白已消除。

### 1.5 谓词 A/B（同一数据快照，仅 SELECT）

```
PROBE AB1-old-predicate-would-delete  INFO ids=[1]
PROBE AB2-new-predicate-would-delete  INFO ids=[]
PROBE AB3-live-code-rows              INFO ids=[1]
PROBE AB4-old-predicate-hits-live-code  FAIL overlap=[1]     # 复现 r2 根因（预期 FAIL）
PROBE AB5-new-predicate-spares-live-code PASS overlap=[]     # 新谓词不碰活码（预期 PASS）
PROBE D2-live-code-redeem PASS 200
```

AB4 的 FAIL 是**故意的对照**：它在同一快照上证明旧谓词必然命中活码，从而证明 high-3 的根因
判断成立，而不是误报。

**high-3 判定：闭合。**

---

## 2. medium-5 —— ✅ 三处改动全部到位且实测生效

### 2.1 `scripts/dev-server.sh` 注入（关键：env 是否压过配置文件）

`scripts/dev-server.sh:111` 新增 `PEEKVIEW_SERVER__BASE_URL="http://127.0.0.1:$PORT"`（`PORT` 在
`:12` 已定义，赋值顺序正确；`make debug-start`/`debug-extra` 均走该脚本）。

**但「有这行」不等于「生效」**：本机 `~/.peekview/config.yaml` 有 `server.base_url: https://s4.vide.cc:19093`，
而 `PeekConfig.__init__`（`config.py:491`）**在 debug 模式下仍会读该文件**。故必须验证 env 是否赢：

```
PROBE M5-file-config INFO config.yaml server.base_url='https://s4.vide.cc:19093'
PROBE M5-effective-base-url PASS debug_mode=True server.base_url='http://127.0.0.1:8899'
PROBE M5-e2e-origin-debug-port PASS Origin=http://127.0.0.1:8899 -> 200 {"decision":"approve",...}
PROBE M5-stale-prod-origin-now-rejected PASS Origin=https://s4.vide.cc:19093 -> 403
```

**env 覆盖生效**：配置文件里的生产源被挤掉，debug Origin 由 403 变 200，且旧的生产 Origin 反被 403。
这解决了上轮「E2E 的 `Origin: BASE_URL` 恒 403、BDD-45 反向对照无法通过」的问题（E2E
`tpv0107-auth-oauth.spec.ts:582/593` 用 `BASE_URL`，默认 `http://127.0.0.1:8888`）。

### 2.2 文档三处改动

| 检查 | 命令 | 结果 |
|---|---|---|
| `CSRF_ORIGIN_UNCONFIGURED` 出现次数 | `grep -c` | **2**（§1.2 约束正文 `:31-35` + §6 排障表 `:205`） |
| `SIGNING_SECRET` 出现次数 | `grep -c` | **1**（§1.2 `:36`，含「默认空 ⇒ 回落会话密钥 / 风险 / 建议显式设置」） |
| §6 排障表新增行 | 直读 `:205` | 「授权确认页点了没反应，返回 `403 CSRF_ORIGIN_UNCONFIGURED`」→ 指向 §1.2 最后两条 |

§1.2 `:31-35` 的措辞覆盖了我上轮要求的三点：①「必须配置 `SERVER__BASE_URL` 或 `OAUTH__ISSUER_URL`，
否则一律 403」；②反代/单机两种配法（且注明 `make debug-start` 已自动注入）；③**显式声明
`server.cors_origins` 不是同源基准、不能替代**（这是 high-1 修法的核心边界，必须写清）。

**medium-5 判定：闭合。**

---

## 3. high-1 / high-2 闭合状态（复跑确认，无退化）

### high-1（CSRF 同源自证）—— ✅ 仍闭合

```
PROBE high1-evil+evil PASS status=403 grants=0  CSRF_ORIGIN_REJECTED
PROBE high1-cors-allowlisted PASS status=403 grants=0
PROBE high1-normal-same-origin PASS status=200 grants=1
PROBE high1-failclosed-unconfigured PASS status=403 CSRF_ORIGIN_UNCONFIGURED
PROBE high1-issuer-only-origin PASS status=200 grants=1
PROBE high1-referer-with-path INFO 200   # Referer 带路径经归一化后仍正确
```

`allowed_origins()`（`csrf.py:52-80`）仍**只**取 `oauth.issuer_url` 与 `server.base_url`，不并入
`request.base_url`/`Host`/`cors_origins`；空集合 fail-closed。

### high-2（OAuth 端点零限流 + `default_limits` 死代码）—— ✅ 仍闭合

```
PROBE high2-default-limits-deadcode PASS limiter._default_limits=[] has_public_default_limits_attr=False
PROBE high2-oauth-token-429 PASS   x8 @rpm=2 -> [400,400,429,429,429,429,429,429]
PROBE high2-oauth-revoke-429 PASS  x8 -> [400,400,429,429,429,429,429,429]
PROBE high2-authed-consent-context-429 PASS x8 @rpm=3 -> [200,200,200,429,...]
```

既有端点未退化（每条都用**当前真实契约**复测；旧探针报的 422/404 是我 r2 脚本里过期的
payload/路径，非代码回归——已用正确请求体单独复核）：

```
POST /entries x8 @rpm=3 -> [201,201,201,429,429,429,429,429]     # 需 summary 字段
POST /api/v1/captcha/challenge x8 @rpm=3 -> [200,200,200,429,...] # 路径是 /challenge，不是 /captcha
login x6 @rpm_login=2 -> [401,401,429,429,429,429]
register x6 @rpm_login=2 -> [201,201,429,429,429,429]
```

`main.py:485-495` 已无任何 `limiter.default_limits = ...` 赋值（仅剩说明为什么它无效的注释）。

---

## 4. 回归

| 项 | 结论 | 证据 |
|---|---|---|
| 后端全量 `pytest tests/` | **0 failed** | `1285 passed, 3 skipped, 32 warnings in 133.46s`，exit 0 |
| `test_tpv0107_csrf.py` | **7 passed** | 含新红灯 high-3 |
| S1 第一方端点隔离 | 仍 22/22 | `PROBE S1-first-party-403 PASS all 22 endpoints returned 401/403` |
| S2 令牌面 | 仍达标 | `S2-forged[*]` 全 401、`S2-alg-none` 401、`S2-session-jwt-as-at_` 401、`S2-revocation-immediate PASS before=200 revoke=200 after=401` |
| S3 跨站拒绝 | 仍达标 | `S3-cross-origin-valid-token` 403、`S3-no-origin` 403、`S3-cross-referer` 403、`S3-csrf-replay` 403、`S3-same-origin-valid` 200 |
| S5 注入/穿越/开放重定向 | 仍达标 | 5 种 `redirect_uri` 滥用全 400、`S5-pkce-plain` 400、3 种越权 scope 全 400、`S5-file-idor` 404 |
| S7 MCP 不 passthrough | 仍达标 | `client.ts:325-345` `resolveOutboundToken` 仍强制替换 `at_` 为下游 grant |

> 方法学说明：我两次**并发**跑全量 pytest 时，其中一次在 `TestCLIRemoteDelete` 报
> `Connection refused :18888` ERROR —— `test_cli_remote.py:22` 用固定端口 `18888+gwN`，两个
> pytest 进程同时跑必然撞端口。串行重跑 **1285 passed / 0 failed**，且该文件单独跑 **23 passed**。
> 结论：**并发导致的探针冲突，非代码失败**，但也记在这里，避免后续 P5 复现同一假阳性。

---

## 5. 剩余 MEDIUM / LOW 逐条裁决（全部「可接受并记录」，逐条给保留理由 + 承接阶段）

### 已闭合

| 编号 | 状态 | 依据 |
|---|---|---|
| medium-2（`oauth_consent_pending` 无清理） | ✅ **闭合** | 谓词收窄后仍有界：TTL+限流封顶 60 行、到期一次请求收敛（BND1/BND2），且死行确被清（B2/B3/C1） |
| medium-5（fail-closed 未文档化 + dev 未注入） | ✅ **闭合** | §1 的三条实测 + §2 的三处文档 |

### 仍开放但接受

| 编号 | 保留理由 | 承接阶段 |
|---|---|---|
| **medium-1** scope 受限凭证可做资源存在性 oracle | **本轮已收窄**：GET 路径现在也统一 404（`m1-oracle-GET-entry`/`-GET-reads` 均 PASS），仅写方法仍 `existing=403 / missing=404`（DELETE/PATCH FAIL）。残留需要攻击者先持有 `scopes` 非 NULL 的 `at_`（存量 `pv_` 全为 NULL=全权），且只泄漏存在性。属 L4 统一化的独立收敛项，与本次交付方向一致但边界清晰 | **P7**（登记 DEBT） |
| **medium-3** AS 签名密钥默认与 session 共用 | 本轮**已补齐我上轮要求的「记录」动作**：`PEEKVIEW_OAUTH__SIGNING_SECRET` 已进 §1.2（含风险与隔离建议），`grep -c` = 1。契约层面 `at_` 伪造被「token_hash 命中 + 四层状态 + scope 三层交集」挡住（`S2-forged[*]` 全 401），跨面误用被 `at_` 前缀 + `typ` 挡住。残留仅是「一次磁盘泄露影响两面」，属纵深防御锦上添花，且已有 `config.py:416-419` 的逃生口 | **P8**（发布文档已述，无需改代码） |
| **medium-4** 有效 share 链接对已归档私有 entry 返回正文 | **既有缺陷，非本次引入**：`get_entry_with_share` 与 `git show HEAD:` 版本判定逻辑逐行一致（只看 `is_public`/`expires_at`/`verify_share_token`，不看 `status`）；`share_service.create_share` 本已拒绝为 archived 新建 share（设计与实现不一致=既有缺口）。本轮实测仍复现：`archived_share_raw=200 content_leaked=True`。**唯一与本次交付相关的是 `api/files.py:151` 硬编码 `status="active"`（low-6）**，它把该缺口固化进了新代码 | **P7**（DEBT，与 low-6 一并修） |
| **medium-6** 未认证请求在 consent/admin 端点上不消耗限流配额 | 复测未变：`consent-context`/`consent-submit`/`admin-clients` 未认证 10 次全 401 无 429；而**真正未认证可达**的 `/oauth/token`（`[400,400,429,…]`）与 `/auth/login`（`[401,401,429,…]`）已正确限流。三条 401 早退路径 DB 工作量极小，与 `/oauth/token` 的「未认证即 5 次 DB 往返」本质不同。**边界须知晓：限流不保护「未认证 401 风暴」** | **P7**（备注；P5/P6 抗压验收应按「已认证」口径度量） |

### LOW（7 条，全部不阻塞）

| 编号 | 本轮状态 | 承接 |
|---|---|---|
| low-1 `redirect_uri` 不校验 scheme | 未处理（`server.py:351-353` 仅校验非空，无 scheme 白名单；`grep scheme` 零命中）。缓解：注册需管理员权限 + `:176` 精确字符串匹配，故只有管理员能注册 `javascript:` | P7/DEBT |
| low-2 无 pending 分支可写攻击者可控 `code_challenge` | 未处理（`store.py:676` 仅 `if pending_id is not None`，无 else 断言）。**实际不可达**：`save_authorization_code` 唯一调用点 `server.py:249` 恒传 `consent_pending_id=pending.id`（`server.py:266`） | P7（建议加断言） |
| low-3 撤销/授权无审计日志 | 未处理（`oauth/` 目录仅 `starlette_adapter.py:307` 一处无关 `logger.debug`） | P7 |
| low-4 部署文档缺 `SIGNING_SECRET`/MCP 配置 | **本轮已补**：`SIGNING_SECRET` 1 命中（§1.2），`MCP_OAUTH` 此前已 9 命中 | ✅ 闭合 |
| low-5 MCP 状态文件权限窗口 | 未处理（`oauth-provider.ts:132` 仍 `writeFileSync(tmp, …, {mode:0o600})` 后 `:133` `writeFileSync(filePath, readFileSync(tmp))` **不带 mode**、`:135` 事后 `chmodSync`）。窗口仍在，但需本地同机攻击者 | P7（一行修法） |
| low-6 `api/files.py:151` 硬编码 `status="active"` | 未处理（该行仍为 `status="active"`） | P7（与 medium-4 一并修） |
| low-7 `add_dirs` 目录级无 allowlist | 未处理（`file_service.py` 本任务零改动，既有缺陷） | DEBT（既有） |

---

## 6. 严重性分级汇总

| 级别 | 计数 | 编号 |
|---|---|---|
| **CRITICAL** | **0** | — |
| **HIGH** | **0** | ~~high-1~~ 闭合 / ~~high-2~~ 闭合 / ~~high-3~~ **本轮闭合** |
| **MEDIUM** | **4 开放**（2 已闭合） | 开放：medium-1（本轮收窄至写方法）、medium-3（已记录）、medium-4（既有）、medium-6；闭合：medium-2、medium-5 |
| **LOW** | **6 开放**（1 已闭合） | low-1/2/3/5/6/7 开放，low-4 已闭合 |

**最高严重级别：MEDIUM。是否阻塞发布：否 ⇒ `status: approved`。**

---

## 7. STRIDE 摘要（本轮变化）

| 威胁 | 相关控制 | 本轮结论 |
|---|---|---|
| **S**poofing | `at_` 前缀 + `typ` 双向拦截；OAuth 令牌不能当 session；签名密钥共用=medium-3（已记录） | 无变化，达标 |
| **T**ampering | 授权码 `code_used_at` CAS 单次消费；refresh 轮换链撤销；CSRF 单次消费 | **增强**：清理谓词不再误删活码（high-3） |
| **R**epudiation | 撤销/授权无审计日志（low-3） | 未变，DEBT |
| **I**nformation disclosure | 私有 entry 非 owner 404；`PEEKVIEW_DEBUG_MODE` 下生产路径拦截；medium-4（archived+share）/medium-1（写方法 oracle） | medium-1 收窄，medium-4 为既有 |
| **D**enial of service | 限流三大 OAuth 面 + login/register/entries/captcha；`oauth_consent_pending` 有界 | **达标**：high-2 闭合 + 有界性实测 |
| **E**levation of privilege | L3→L2→L4 严格序；`security/` 零 `is_admin`（除 `user_permission.py:54` 唯一消费点） | 无变化，达标 |

---

## 8. 未验证断言（本轮我明确没做到的）

1. **未在真实浏览器做跨站 PoC。** 用 ASGI 客户端（与 httpx 同能力），判定依据是代码语义 + 多种
   Origin 的实测状态码。
2. **未实测 MCP 客户端在真实网络下的端到端成功率。** high-3 我证明的是**确定性**
   （跨用户删除已消失、旧谓词下必然失败），不是「MCP 端到端压测失败率」。
3. **未测高并发下 CAS 竞态**（code 单次消费、refresh 轮换、CSRF 单次消费），仅核实 SQL 形态。
4. **未跑前端单测 / `make lint` / `make typecheck` / MCP `test:unit`**（本轮职责是安全复审，
   这些由主 Agent 的 P5 门禁覆盖）。
5. **未验证生产机 `~/.peekview/.secret_key` 的实际文件权限**（只能证明代码用 `0o600` 创建）。
6. **medium-5 的 env 覆盖链是在「本机 `~/.peekview/config.yaml` 恰有 `base_url`」条件下实测的**；
   无该文件的机器走 `CSRF_ORIGIN_UNCONFIGURED`（按代码路径确认，未在干净 HOME 下实跑）——
   两条路都指向「配置后即 200」，不影响裁决。
7. **未验证 `~/.peekview/config.yaml` 里 `server.port: 13001` 与 dev 的 `PEEKVIEW_PORT` 交互**——
   实测 `M5-effective-base-url` 显示 `port=13001` 仍来自文件，但 `base_url` 已正确指向 `:8899`；
   `port` 不参与 Origin 校验，故无影响，仅记录该观察。
8. **medium-3 的裁决依赖「`at_` 伪造不可行」这一实测前提**；若未来去掉四层库状态校验，须重估。

---

## 9. 结论

`status: approved`

- **CRITICAL 0 / HIGH 0**：上轮 3 个 HIGH 全部闭合。high-1、high-2 复跑无退化；**high-3 本轮
  独立复验闭合**（跨用户 code 兑换 200、死行仍被清、旧谓词变异即返 400、配套红灯生效）。
- **medium-5 闭合**：`dev-server.sh:111` 注入经实测**压过** `~/.peekview/config.yaml` 的生产
  `base_url`（debug Origin 由 403→200，生产 Origin 反被 403）；文档三处到位
  （`CSRF_ORIGIN_UNCONFIGURED` ×2、`SIGNING_SECRET` ×1、§6 排障行）。
- **回归**：1285 passed / 3 skipped / 0 failed（exit 0）。
- **剩余 4 个 MEDIUM + 6 个 LOW 全部为「可接受并记录」**，逐条理由与承接阶段见 §5：
  medium-1（收窄至写方法）、medium-3（已记录，P8 文档已述）、medium-2/5 已闭合、
  medium-4/low-6 为既有缺口且共用一处修法（P7 + DEBT）、medium-6/low-1/2/3/5/7 进 P7。
- **建议进 P5**；P7 需承接的项：medium-1 的 L4 写路径统一、medium-4 + low-6 的 `Resource.for_entry`
  改造、low-2 的 else 断言、low-5 的单行 `mode`。

`[PROD_NOT_TOUCHED]` 已全程遵守：无 git 写操作、无源码/测试编辑，唯一写入为本文件
（frontmatter 经 `agate-md-field-set.py`）。全部探针位于 `.agate-tmp/p4-cso-r3/`
（`.gitignore:105` 已忽略），未启动任何 `:8080` 实例、未触碰 `~/.peekview/peekview.db`。
