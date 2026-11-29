---
phase: P3
task_id: TPV0107
type: progress
parent: P3-dispatch-context-test-designer-backend.md
trace_id: TPV0107-P3-progress-backend-20261129
status: completed
created: '2026-11-29'
agent: test-designer
---

# P3-progress-backend — TPV0107 后端域 TDD 红灯测试设计进展

## 1. 上游阅读与关键约束确认
- 已读 `test-designer.md`、`P3-dispatch-context-test-designer-backend.md`、`P1-requirements.md`、`P2-design.md`、`P2-review.md` 及 `conftest.py` / `factories.py` / 既有路由与测试。
- 发现 `importlib.util.find_spec("peekview.security.credential")` 在父包 `peekview.security` 尚不存在时会直接抛 `ModuleNotFoundError`；改写为逐段探测 `_find_spec_safe`，使未实现模块全部触发纯 `AssertionError`。
- `decode_access_token` 签名尚未增加 `audience` 参数，先通过 `inspect.signature` 断言触发纯 `AssertionError`。

## 2. 测试文件产出（8 个新建文件）
- `backend/tests/test_tpv0107_credential.py`（10 cases）
- `backend/tests/test_tpv0107_grant_protocol.py`（6 cases）
- `backend/tests/test_tpv0107_access_decision.py`（9 cases）
- `backend/tests/test_tpv0107_fitness.py`（6 cases）
- `backend/tests/test_tpv0107_oauth_as.py`（4 cases）
- `backend/tests/test_tpv0107_oauth_lifecycle.py`（5 cases）
- `backend/tests/test_tpv0107_csrf.py`（4 cases）
- `backend/tests/test_tpv0107_wellknown.py`（11 cases）

## 3. 自检实测记录
- `pytest tests/test_tpv0107_*.py --tb=short -q`：55 failed, 0 passed, 0 error（exit 1，纯 `AssertionError`，0 `ModuleNotFoundError` / 0 `Traceback`）。
- `check-platform-assumptions.py` 对 8 个新文件：0 命中（exit 0）。
- `ruff check tests/test_tpv0107_*.py`：All checks passed（exit 0）。
- `check-frontmatter.py` 校验 `P3-test-cases-backend.md` 与 `P3-progress-backend.md`。
