# Current state

## Status

- Project: API integration.
- Active phase: Phase 5 ([EFLOW-6](https://angel231995.atlassian.net/browse/EFLOW-6)), authorized by the owner on 2026-12-03.
- Last completed phase: Phase 4 ([EFLOW-5](https://angel231995.atlassian.net/browse/EFLOW-5)), purchase justification accepted by the owner on 2026-12-03.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) tracks nine phases. The [roadmap](ROADMAP.md) records the sequence and approval gates.

Review the [Phase 5 extraction and recovery evidence](docs/validation/phase-5.md) for [EFLOW-22](https://angel231995.atlassian.net/browse/EFLOW-22) and [EFLOW-23](https://angel231995.atlassian.net/browse/EFLOW-23). Phase 5 awaits owner acceptance before warehouse modeling starts.

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

Odoo and its operational PostgreSQL are running locally. The [phase validation](docs/validation/phase-1.md) records startup, persistence, permissions, recovery and inspection checks. The [approved design](DECISIONS.md) defines the synthetic-only pilot.

The [Phase 2 checks](docs/validation/phase-2.md) document the pilot data in Odoo. The Phase 3 pilot records purchase, transfer, sales and credit workflows. The [reconciliation](docs/validation/phase-3.md) reports eight ending units and two net delivered units.

The purchase justification addon is installed locally and enabled for Nexus Distribution. The existing Phase 3 pilot still reconciles after installation.

The local JSON-2 integration reads the synthetic ERP through a restricted identity and loads a separate PostgreSQL landing database. The full comparison, incremental restart and deletion handling are recorded in [Phase 5 validation](docs/validation/phase-5.md).

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
