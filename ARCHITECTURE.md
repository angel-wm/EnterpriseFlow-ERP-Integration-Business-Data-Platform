# Architecture

**Proposed baseline — Phase 0 review required.** No infrastructure is deployed.

## System boundaries

```text
Python synthetic business simulator
    -> supported Odoo API / business workflows
    -> Odoo Community + operational PostgreSQL
    -> Python incremental API extraction
    -> separate analytical PostgreSQL (raw)
    -> dbt staging -> intermediate -> dimensional marts
    -> Power BI Desktop semantic model and reports
```

Use Docker Compose for Odoo and two independent PostgreSQL containers with separate databases, volumes, roles and credentials. Reuse one compatible PostgreSQL image where practical. Odoo 19 Community and the already downloaded PostgreSQL 18.7 Bookworm image are candidates; confirm official requirements, API access and supported workflows in EFLOW-31 before pinning versions. No direct writes into ERP tables from integration/simulation.

## Integration and analytics

Prefer version-supported API (JSON-2 candidate; validate Community access and alternatives). Use least privilege, timeouts, pagination, explicit fields, incremental watermark based on write_date plus stable ID if supported, overlap/replay, idempotent load, retry/checkpoint, audit logging and archive/deletion handling. Test failures and reconciliation. Establish raw, staging, intermediate and marts; define grain and dimensions/facts for purchases, sales, inventory movements and supported financial events. Reconcile quantities, invoices, credit notes, currencies and tax. Four candidate report areas: procurement, inventory, sales/fulfillment and finance.

## Tooling and security

Use Codex Desktop, GitHub and Jira; no Codex Harness. Use PNPM for JS and uv for Python. Reuse global dbt Core with project-owned models/profiles and validate version compatibility. Keep Odoo and dbt MCP configuration project-local; see [environment](docs/environment.md). MCP servers are development aids, not production dependencies. Default to read-only inspection, explicit authorization for mutations, credentials outside Git, restricted network access and separate service accounts. Verify backup and restore.

## Candidate repository layout

```text
infrastructure/       Compose and environment examples
odoo/addons/          justified custom addon
simulation/           deterministic fixtures and workflow simulator
integration/          API extraction and loading
warehouse/            database contracts and setup
analytics/dbt/        dbt project
portfolio/powerbi/    report artifacts
tests/                automated validation
docs/                 guides, handoffs, evidence
.codex/config.toml    project MCP settings (no secrets)
.github/              CI when justified
```

Layout is illustrative; do not create scaffolding or install project dependencies before the appropriate phase. See [roadmap](ROADMAP.md).
