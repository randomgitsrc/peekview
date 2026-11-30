---
phase: P4
task_id: TPV0107
type: progress
parent: P4-dispatch-context-implementer-b12b.md
trace_id: TPV0107-P4-progress-b12b-20261129
status: completed
created: '2026-11-29'
agent: implementer
---

# P4-progress-b12b — `b12b-revocation-metrics` 实现进展

## 1. 上游阅读与契约核对
- 已读 `implementer.md` 与 `P4-dispatch-context-implementer-b12b.md`。
- 已读 `backend/tests/test_tpv0107_oauth_lifecycle.py` 中的 `test_bdd_21_revocation_latency_script_outputs_method_value_environment` 与 `test_bdd_20_*`：
  - `test_bdd_21_*` 以 `[sys.executable, "scripts/measure-revocation-latency.py", "--json"]` 无值 flag 调用脚本，并直接对 `stdout` 执行 `json.loads(proc.stdout)`。
  - 要求 `report.get("results", report)` 为 `list` 且 `len >= 4`，每项均含 `method`、`latency_ms`（或 `measured_value`）、`environment`。
- 已读 `scripts/probe-runtime-baseline.py`、`P2-design.md`（BDD-21 / R7 / `b12b-revocation-metrics`）与 `P1-requirements.md`（BDD-21）。
- 核实当前仓库 `backend/peekview/` 尚未落地 `peekview.oauth` 与 `PeekOAuth`：OAuth Grant/Client 撤销部分在 AS 未就绪前安全标记 `status: "skipped"`，AS 批就绪后自动切换为真实隔离实测。

## 2. 产物创建
- 新建 `scripts/measure-revocation-latency.py`（未修改任何其他仓库文件）：
  - 支持 `--data-dir`（默认自动使用 `TemporaryDirectory`，并硬拒绝 `~/.peekview/` 及其子路径）与 `--json [PATH]`（无参输出纯 JSON 至 stdout，传路径则落盘）。
  - 强制设置 `PEEKVIEW_DEBUG_MODE=1`、`PEEKVIEW_AUTH__CAPTCHA_ENABLED=0`、`PEEKVIEW_SERVER__RATE_LIMIT_ENABLED=0` 并显式构造隔离 `PeekConfig` + `TestClient(app)`。
  - 实测 `api_key_revoke`、`share_revoke`、`user_disable` 与 `oauth_grant_revoke`（AS 未就绪时标记 `skipped`，就绪后自动实测 `oauth_grant_revoke` + `oauth_client_disable`），并附带 `token_verification_latency_ms` 校验基准（R7）。

## 3. 自检实测结果
- 隔离试跑：`backend/.venv/bin/python scripts/measure-revocation-latency.py --data-dir .agate-tmp/b12b-verify/data --json` exit 0，三类已有撤销实测通过（`api_key_revoke` 7.812 ms、`share_revoke` 8.476 ms、`user_disable` 11.444 ms），`oauth_grant_revoke` 标记 `skipped`，`~/.peekview/` 越界校验返回 exit 1。
- 契约单测：`cd backend && .venv/bin/python -m pytest tests/test_tpv0107_oauth_lifecycle.py -k test_bdd_21 -v` → 1 passed。
- `check-platform-assumptions.py scripts/measure-revocation-latency.py` → 0 命中（exit 0）。
- `cd backend && .venv/bin/ruff check ../scripts/measure-revocation-latency.py` → All checks passed（0 error）。
