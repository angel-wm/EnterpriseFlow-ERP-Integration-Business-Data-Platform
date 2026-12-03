# Current state

## Status

- Project: Synthetic master data.
- Active phase: Phase 2 ([EFLOW-3](https://angel231995.atlassian.net/browse/EFLOW-3)), authorized by the owner on 2026-12-03.
- Last completed phase: Phase 1 ([EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2)), infrastructure accepted by the owner on 2026-12-03.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) tracks nine phases. The [roadmap](ROADMAP.md) records the sequence and approval gates.

Start [EFLOW-15](https://angel231995.atlassian.net/browse/EFLOW-15) with the reproducible Python environment in [EFLOW-61](https://angel231995.atlassian.net/browse/EFLOW-61), then implement deterministic master-data fixtures. [EFLOW-16](https://angel231995.atlassian.net/browse/EFLOW-16) verifies repeatable imports and reconciles source and ERP totals.

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

Odoo and its operational PostgreSQL are running locally. The [phase validation](docs/validation/phase-1.md) records startup, persistence, permissions, recovery and inspection checks. The [approved design](DECISIONS.md) defines the synthetic-only pilot.

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
