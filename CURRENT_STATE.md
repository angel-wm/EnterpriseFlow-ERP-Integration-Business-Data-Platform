# Current state

## Status

- Project: ERP infrastructure.
- Active phase: Phase 1 ([EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2)), authorized by the owner on 2026-12-03.
- Last completed phase: Phase 0 ([EFLOW-1](https://angel231995.atlassian.net/browse/EFLOW-1)), design accepted by the owner on 2026-12-03.
- Bootstrap: [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed after repository, tool inventory and MCP checks.
- Codex Harness: declined by owner on 2026-12-03; not installed (EFLOW-34).

## Planned work

The [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) tracks nine phases. The [roadmap](ROADMAP.md) records the sequence and approval gates.

Start Phase 1 with [EFLOW-13](https://angel231995.atlassian.net/browse/EFLOW-13), which verifies prerequisites, tests the candidate images and establishes reproducible Compose startup. Then complete [EFLOW-14](https://angel231995.atlassian.net/browse/EFLOW-14) with configuration, permissions, recovery and MCP evidence.

## Implementation and evidence

[Environment](docs/environment.md) and [bootstrap validation](docs/validation/bootstrap.md) record the workstation inventory and deferred dependencies. [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58) records read-only checks for the global Power BI, Playwright, PostgreSQL and Context7 MCPs.

This checkpoint precedes the first Odoo deployment. The [approved design](DECISIONS.md) defines a synthetic-only pilot and the evidence required before later phases.

This file records project status. Publication can be established only from the repository/ref actually retrieved; this file does not certify local work or deployment.
