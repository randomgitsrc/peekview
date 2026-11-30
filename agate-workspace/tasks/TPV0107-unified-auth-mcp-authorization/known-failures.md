---
task_id: TPV0107
generated_by: main-agent
---
# 预存失败 / 既有缺陷登记（TPV0107）

> 语义：登记**本任务之前就存在**、与本任务无关的失败或缺陷。P5/P6 的「全绿」类判据按
> 「本次任务引入的失败 = 0」计算，本文件条目逐条豁免。
> 本任务 P5/P6 实测：**本次引入的失败 0 项**（后端 1287 passed / 前端 1550 passed / MCP 332 passed，均 0 failed）。

## 一、测试执行层面的偶发/环境项（非代码缺陷）

| # | 现象 | 核实依据 | 判定 |
|---|---|---|---|
| 1 | 前端 `make test-frontend` 偶发 1 项失败 | 首次出现后连续 3 次复跑均 **1550 passed / 0 failed**；失败项与非本任务改动无关联 | 偶发，非本任务引入 |
| 2 | 并发跑两遍全量 `pytest` 时 `test_cli_remote.py::TestCLIRemoteDelete` 报 Connection refused | 该文件 `:22` 使用固定端口 `18888+gwN`，两进程并行必然相撞；**串行执行该文件 23 passed**，全量串行 0 failed | 探针冲突，非代码缺陷 |

## 二、既有产品缺陷（本任务范围外，已裁决不修）

| # | 缺陷 | 核实依据 | 承接 |
|---|---|---|---|
| 3 | `allow_local` 旁路：`server.api_key` 为空时，无凭证 `DELETE /api/v1/entries/{slug}` 返 200 且真删除 | P1 §1.2 表四 ※ 注 + P1 §7 Q15；`api/entries.py:477` 与 `entry_service.py:993` 首部早退。**户主策略裁定不纳入本任务**（改变既有 local 模式部署语义，属产品/兼容判断） | 登记为已知风险；交 S1/后续任务 |
| 4 | `add_dirs` 根目录未做 allowlist 校验（越界目录返回 201 空 entry，逐叶子拒绝故零内容泄漏） | cso 审计 low-7；`services/file_service.py:108` 与 `git show HEAD~2` **逐字相同** ⇒ 本任务零改动该文件 | 既有缺陷，已在 P8 登记 **DEBT0024** |
| 5 | share 链接对**已归档** entry 仍返回正文 | cso 审计 medium-4；`get_entry_with_share` 与 HEAD 逐行相同 | 既有缺陷，已在 P8 登记 **DEBT0025** |
| 6 | AS 签名密钥默认回落会话 JWT 密钥（一次磁盘泄露同时影响两面） | cso 审计 medium-3；已裁定「可接受并记录」，并在 `docs/process/oauth-deployment.md` §1.2 给出隔离建议（`PEEKVIEW_OAUTH__SIGNING_SECRET`） | 已文档化，不阻塞 |
| 7 | `SettingsView` 移动端「用户管理」分区标题重复渲染两次 | vision 报告附带发现；`SettingsView.vue:52`（`h2`）+ `UserManagerTab.vue:4`（`h1`）。`git show HEAD~2` 同样存在 ⇒ 非本任务引入 | 既有 UI 瑕疵，按三分法不登记 DEBT（v0.28.0 逐字同构），仅在此留存 |

## 三、本任务**已修复**并加守护的缺陷（列此仅为对照，不属豁免）

P4 期间经独立评审发现并修复 9 项（含 2 项我方自引入），均已有红灯测试与变异验证，详见 `P4-review.md` §3。**这些不计入失败。**
