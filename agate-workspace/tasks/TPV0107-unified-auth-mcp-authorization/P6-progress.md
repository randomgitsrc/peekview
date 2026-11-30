# P6-progress — TPV0107 验收

## verifier 自检与产出（2026-11-30）

- 产出：`P6-acceptance.md`（frontmatter pass=43 / fail=2 / ui_affected=true / p5_evidence_reuse=false）
  + `P6-evidence/`（9 个文件：bdd-probe.json、logs/×6、screenshots/×2）
  + `vision-reports/bdd-40-41.yaml`（结构化视觉证据，blocker_count=0，基于 verifier 亲自看图复核）
- 独立复跑（不采信 P5 自述）：
  - 后端 TPV0107 全量：64 passed（逐用例名落盘）
  - MCP OAuth：22 passed（逐用例名落盘）
  - E2E：15 passed（test_bdd_40 有 1 次 flaky，retry 后通过）
  - 基线探针：exit 0，但 A1–A13 静态断言 **FAIL 9 条**
- 判定：45 条 BDD 全覆盖，PASS 43 / FAIL 2。
  - **BDD-1 FAIL**：探针 A1–A13 与 P1 §1.6「19 条全 PASS」不符（9 条漂移，其中 A9 为探针正则
    不容忍换行导致的**误报**；另裸 python3 跑会 ModuleNotFoundError）。
  - **BDD-36 FAIL**：MCP-over-OAuth 端到端仅有 MSW mock 证据；tests/{e2e,integration}/ 内
    oauth 命中 0；test:integration 不在 gate_commands 且 P5 未跑。
- 关于探针硬编码：`scripts/probe-tpv0107-bdd.py` 有 16 条 BDD 为硬编码 True 自述文案，
  本报告对所有此类条目改以自动化测试真实断言或独立复核为证据。
- FAIL 2 条 → 按 P6 卡片「FAIL > 0 → gate exit 1 → 回 P4」，本阶段不能推进 P7。
