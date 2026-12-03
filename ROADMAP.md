# Roadmap

**Draft plan, not phase approval.** Jira tracks the existing nine epics, 21 tasks and 34 subtasks. The repository is authoritative for technical state and evidence. See [current state](CURRENT_STATE.md).

| Phase | Jira epic | Deliverable / gate |
| --- | --- | --- |
| 0 — Formal design | [EFLOW-1](https://angel231995.atlassian.net/browse/EFLOW-1) | Environment audit, feasibility, approved specification, architecture, decisions and measurable gates |
| 1 — ERP infrastructure | [EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2) | Versioned Compose, Odoo, operational PostgreSQL, access controls, backup/restore, ERP MCP smoke tests |
| 2 — Master data | [EFLOW-3](https://angel231995.atlassian.net/browse/EFLOW-3) | uv-locked simulation environment, deterministic seed/import, integrity and count checks |
| 3 — Business processes | [EFLOW-4](https://angel231995.atlassian.net/browse/EFLOW-4) | Manual workflows then reproducible synthetic transactions, exceptions and reconciled balances |
| 4 — ERP customization | [EFLOW-5](https://angel231995.atlassian.net/browse/EFLOW-5) | One justified addon with install/upgrade/access and regression tests |
| 5 — API integration | [EFLOW-6](https://angel231995.atlassian.net/browse/EFLOW-6) | Authenticated incremental pipeline, idempotence, retry/checkpoint and recovery evidence |
| 6 — Warehouse/modeling | [EFLOW-7](https://angel231995.atlassian.net/browse/EFLOW-7) | Separate analytical PostgreSQL, compatible global dbt, local dbt MCP, dimensional models and reconciliation |
| 7 — BI | [EFLOW-8](https://angel231995.atlassian.net/browse/EFLOW-8) | KPI contracts, Power BI report and source-to-report validation |
| 8 — Validation/release | [EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9) | Clean setup, failure recovery, CI, documentation audit, release owner sign-off |

## Phase rules

Use phase-based, solo Kanban work tracking; no mandatory Scrum or harness. Prefer one active task at a time; actual board WIP configuration is not changed. Start Phase 0 only with owner authorization; no Phase 1 implementation before Phase 0 approval. Before each subsequent phase, record predecessor evidence, limitations and owner acceptance. Jira status alone never authorizes implementation.

## Next work

Finish bootstrap evidence and verify global MCP operation (EFLOW-55/56/57/58). Confirm documentation adoption (EFLOW-32/33) and owner decision not to use Harness (EFLOW-34). Review scenario and official feasibility (EFLOW-10/30/31), refine these drafts, then request owner approval of specification and gates (EFLOW-12/35). No phase is complete yet. Deferred installations are listed in [environment](docs/environment.md).
