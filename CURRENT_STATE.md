# Current state

## Status

- Project: ERP infrastructure.
- Active phase: Phase 1 ([EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2)), authorized by the owner on 2026-12-03.
- Last completed phase: Phase 0 ([EFLOW-1](https://angel231995.atlassian.net/browse/EFLOW-1)), design accepted by the owner on 2026-12-03.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) tracks nine phases. The [roadmap](ROADMAP.md) records the sequence and approval gates.

The [EFLOW-13](https://angel231995.atlassian.net/browse/EFLOW-13) Compose baseline passed startup and persistence checks. [EFLOW-14](https://angel231995.atlassian.net/browse/EFLOW-14) has company configuration, permissions, recovery and MCP evidence. Verify project-local MCP discovery from a new Codex Desktop session and obtain Phase 1 owner acceptance before starting Phase 2.

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

Odoo and its operational PostgreSQL are running locally. The [phase validation](docs/validation/phase-1.md) records startup, persistence, permissions, recovery and inspection checks. The [approved design](DECISIONS.md) defines the synthetic-only pilot.

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
