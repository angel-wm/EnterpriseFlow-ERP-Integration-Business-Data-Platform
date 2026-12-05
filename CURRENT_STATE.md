# Current state

## Status

- Project: Portfolio release approved and published on GitHub.
- Active phase: None.
- Last completed phase: Phase 8 ([EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9)), approved by the owner on 2026-12-05.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

All nine planned phases are complete. The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) and [roadmap](ROADMAP.md) retain the work and acceptance criteria.

The pilot passed the clean-clone and recovery checks. The [24-month regional history](docs/validation/phase-8.md#regional-profiles-and-sidebar-layout) reconciled from isolated Odoo through Power BI. The [five-page gallery](bi/README.md#portfolio-report-pages) accompanies the dashboard acceptance in [EFLOW-68](https://angel231995.atlassian.net/browse/EFLOW-68). Private publication is recorded in [EFLOW-29](https://angel231995.atlassian.net/browse/EFLOW-29), and the owner approved the complete release in [EFLOW-54](https://angel231995.atlassian.net/browse/EFLOW-54).

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

The local Compose setup provides Odoo and its operational PostgreSQL. The [phase validation](docs/validation/phase-1.md) records startup, persistence, permissions, recovery and inspection checks. The [approved design](DECISIONS.md) defines the synthetic-only pilot.

The [Phase 2 checks](docs/validation/phase-2.md) document the pilot data in Odoo. The Phase 3 pilot records purchase, transfer, sales and credit workflows. The [reconciliation](docs/validation/phase-3.md) reports eight ending units and two net delivered units.

The purchase justification addon is installed locally and enabled for Nexus Distribution. The existing Phase 3 pilot still reconciles after installation.

The local JSON-2 integration reads the synthetic ERP through a restricted identity and loads a separate PostgreSQL landing database. The full comparison, incremental restart and deletion handling are recorded in [Phase 5 validation](docs/validation/phase-5.md).

The [analytical warehouse](warehouse/README.md) builds 25 dbt models from the Odoo landing database. [Phase 6 validation](docs/validation/phase-6.md) records the 90 passing data tests, stable rebuild and pilot reconciliation.

The [Power BI project](bi/README.md) refreshes from the analytical warehouse and provides procurement, inventory, fulfillment and finance reports. [Phase 7 validation](docs/validation/phase-7.md) records 19 passing DAX checks and the report filter results.

[Phase 8 validation](docs/validation/phase-8.md) records the isolated replay, extraction recovery, Desktop refresh and hosted CI checks.

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
