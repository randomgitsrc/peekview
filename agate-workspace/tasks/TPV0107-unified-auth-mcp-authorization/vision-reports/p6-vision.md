---
phase: P6
task_id: TPV0107
type: vision-report
parent: P6-acceptance.md
trace_id: TPV0107-P6-vision-20261130
status: done
created: '2026-11-30'
agent: vision-analyst
prod_touched: false
---

# P6 视觉验收报告（TPV0107）

> 工具：`vision-engine` skill（`comprehensive` role）。证据：`evidences/desktop_1280x800.png`（1280×800）、`evidences/mobile_390x844.png`（390×844）。
> 生成方式：`E2E_SPEC=e2e/tpv0107-auth-oauth.spec.ts make debug-test` 在断言通过后截图（已 `scrollIntoViewIfNeeded` 到目标区域）。

## 桌面 1280×800 —— 通过

| 核查项 | vision 结论 |
|---|---|
| 「已授权应用」列表 | **可见，1 条记录**。三个字段齐全：应用标识 `Desktop Viewport App`（粗体）、授权范围 `read · write`（灰）、授权时间 `11/30/2026, 03:22 PM`（等宽灰） |
| 撤销按钮 | **存在且可见**：卡片右侧白底浅灰边框圆角按钮，红字 `Revoke`，无 disabled 特征 |
| 布局 | **正常**：顶栏 / tab 行 / 标题 / 卡片依次垂直排列，无重叠、无横向溢出、无文字截断；下方空白为内容较少的正常留白 |
| 空态/错误态 | **均无**（列表有记录，非空态） |

### vision 提出但经 DOM 客观复核否定的疑点

vision 报告「`Profile` 与 `Authorized Apps` 两个 tab 同时呈蓝色+下划线」。主 Agent 用真实浏览器**逐 tab 读取 DOM class 与计算样式**：

```
Profile          active=false color=rgb(101,109,118) border=rgba(0,0,0,0)
Security         active=false color=rgb(101,109,118) border=rgba(0,0,0,0)
API Keys         active=false color=rgb(101,109,118) border=rgba(0,0,0,0)
Authorized Apps  active=true  color=rgb(9,105,218)   border=rgb(9,105,218)
用户管理          active=false color=rgb(101,109,118) border=rgba(0,0,0,0)
```

**结论：只有 `Authorized Apps` 处于 active 态**，其余 4 个均为灰色且 `border-bottom-color` 为透明（CSS 为 `border-bottom: 2px solid transparent`，仅 `.active` 染色）。vision 的判断是截图抗锯齿导致的误读，**非实现缺陷**。

## 移动 390×844 —— 通过

| 核查项 | vision 结论 |
|---|---|
| 列表三字段 | **全部可见且完整**：`Mobile Viewport App` / `read · write` / `11/30/2026, 03:29 PM`，竖排堆叠，无截断无省略号 |
| 撤销按钮 | **可见**：卡片右下内侧红字 `Revoke`，未被边缘切到，未隐藏进菜单 |
| 横向溢出 | **无**：所有文本/按钮/图标均在卡片与屏幕宽度内，右侧留白充足，无横向滚动条 |

（首次截图未滚动到目标区域，只拍到 Profile/Security，已修正截图逻辑后重出——**属于截图取景问题，不是页面缺陷**。）

## 附带发现：既有视觉问题（非本任务引入，登记不修）

`SettingsView.vue` 移动端第 52 行为 `<h2 class="mobile-section-title">用户管理</h2>`，而 `UserManagerTab.vue:4` 内部又有 `<h1 class="page-title">用户管理</h1>` ⇒ **移动端该分区标题重复渲染两次**。

**核实为既有问题**：`git show HEAD~2:frontend-v3/src/views/SettingsView.vue` 与 HEAD 均含同样的「分区标题 + UserManagerTab」组合，非 TPV0107 引入。按边界纪律不在本任务修复，已登记至 `known-failures.md`。

## 结论

BDD-40 / BDD-41 / BDD-42 / BDD-44 的**视觉可观测面**均通过：列表内容正确、撤销入口可见可用、桌面与移动两档布局无溢出、无重叠、无截断。
