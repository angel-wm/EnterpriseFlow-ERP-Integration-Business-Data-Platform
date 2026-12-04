# Architecture

**Phase 0 design approved on 2026-12-03.** The evidence below supports the proposed versions. Phase 1 validates the exact runtime baseline.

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

Use Docker Compose for Odoo and two independent PostgreSQL containers with separate databases, volumes, roles and credentials. Reuse one compatible PostgreSQL image where practical. Odoo 19 Community and PostgreSQL 18.7 Bookworm remain candidates. The simulation and integration use supported interfaces for ERP writes.

### EFLOW-31 feasibility evidence

| Area | Source evidence and remaining verification |
| --- | --- |
| Edition and database | Odoo 19 Community uses LGPLv3. The Odoo 19 installation guide specifies PostgreSQL 13 or later. PostgreSQL 18.7 meets the documented version floor. Test startup, persistence and restore with the exact image pair before pinning it. [Odoo 19 licensing](https://www.odoo.com/documentation/19.0/legal/licenses.html) · [Odoo 19 source install](https://www.odoo.com/documentation/19.0/administration/on_premise/source.html) |
| JSON-2 | Odoo's pricing note limits API access to the Custom plan among its commercial plans. The public 19.0 code contains a bearer-authenticated JSON-2 controller in an auto-installed LGPL module. This supports testing self-hosted Community as the primary candidate. Verify the endpoint in the selected image with a dedicated read-only account, one allowed read and one denied operation. [JSON-2 docs](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html) · [RPC manifest](https://github.com/odoo/odoo/blob/19.0/addons/rpc/__manifest__.py) · [JSON-2 controller](https://github.com/odoo/odoo/blob/19.0/addons/rpc/controllers/json2.py) |
| Finance | The public `account` module includes invoices, credit-note reversal and payment registration. The Community `l10n_pa` module supplies a Panama chart of accounts and tax configuration. Test posted customer invoices, vendor bills, credit notes and any optional manual payment on synthetic data. The portfolio scope excludes electronic filing, bank integrations and statutory reporting. [Invoicing module](https://github.com/odoo/odoo/blob/19.0/addons/account/__manifest__.py) · [Panama module](https://github.com/odoo/odoo/blob/19.0/addons/l10n_pa/__manifest__.py) |

If JSON-2 fails on the selected Community image, verify its module and deployment configuration first. If it remains unavailable, bring a narrowly scoped, authenticated read endpoint backed by the Odoo ORM to design review. That fallback changes the addon scope and requires an owner decision. Keep deprecated RPC endpoints out of the proposed baseline. [Odoo RPC deprecation](https://www.odoo.com/documentation/19.0/developer/reference/external_rpc_api.html)

## Integration and analytics

The [Phase 5 integration](integration/README.md) uses Odoo JSON-2 with explicit fields, a restricted identity and a `write_date` plus ID cursor. It writes to a separate PostgreSQL raw landing area with per-page checkpoints and overlap replay. The [validation](docs/validation/phase-5.md) records restart and archive/deletion behavior.

The [analytical warehouse](warehouse/README.md) builds typed staging views, intermediate views for warehouse locations and posted documents, and dimensional marts in `analytics`. Purchase and sales facts retain order line grain, inventory uses completed stock moves, and finance preserves posted invoice and credit note amounts by source currency. The [Phase 6 evidence](docs/validation/phase-6.md) records the model grain and pilot reconciliation.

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
