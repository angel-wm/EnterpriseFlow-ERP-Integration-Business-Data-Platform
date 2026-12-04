# Current state

## Status

- Project: Analytical warehouse.
- Active phase: Phase 6 ([EFLOW-7](https://angel231995.atlassian.net/browse/EFLOW-7)), authorized by the owner on 2026-12-03.
- Last completed phase: Phase 5 ([EFLOW-6](https://angel231995.atlassian.net/browse/EFLOW-6)), API integration accepted by the owner on 2026-12-03.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) tracks nine phases. The [roadmap](ROADMAP.md) records the sequence and approval gates.

Phase 6 technical checks are complete, including the project-local dbt MCP in Codex Desktop. Owner acceptance is pending. Power BI starts after the owner authorizes Phase 7.

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

Odoo and its operational PostgreSQL are running locally. The [phase validation](docs/validation/phase-1.md) records startup, persistence, permissions, recovery and inspection checks. The [approved design](DECISIONS.md) defines the synthetic-only pilot.

The [Phase 2 checks](docs/validation/phase-2.md) document the pilot data in Odoo. The Phase 3 pilot records purchase, transfer, sales and credit workflows. The [reconciliation](docs/validation/phase-3.md) reports eight ending units and two net delivered units.

The purchase justification addon is installed locally and enabled for Nexus Distribution. The existing Phase 3 pilot still reconciles after installation.

The local JSON-2 integration reads the synthetic ERP through a restricted identity and loads a separate PostgreSQL landing database. The full comparison, incremental restart and deletion handling are recorded in [Phase 5 validation](docs/validation/phase-5.md).

The [analytical warehouse](warehouse/README.md) builds 25 dbt models from the Odoo landing database. [Phase 6 validation](docs/validation/phase-6.md) records the 90 passing data tests, stable rebuild and pilot reconciliation.

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
