# EnterpriseFlow — ERP Integration & Business Data Platform

[Ver versión en español](README.es.md)

[![CI status on main](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/workflows/validate.yml/badge.svg?branch=main&event=push)](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/workflows/validate.yml?query=branch%3Amain+event%3Apush) [![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](docs/release.md#reproduce-the-pilot)

EnterpriseFlow traces a synthetic distribution workflow from Odoo purchasing and fulfillment to a PostgreSQL analytical warehouse and Power BI.

**Status: Complete and published.** The owner approved the Phase 8 portfolio release on 2026-12-05 after the 24-month synthetic history reconciled across Odoo, PostgreSQL, dbt and Power BI. See the [five report pages](bi/README.md#portfolio-report-pages), [release guide](docs/release.md) and [validation results](docs/validation/phase-8.md).

## Portfolio history

The distributor processed 2,700 purchase orders and 2,361 sales orders across six warehouses from December 2024 through November 2026. Partial receipts and dispatches produced a 94.64% receipt rate and a 93.13% dispatch rate. The report includes 585 customers with orders and movement across all 1,500 catalog products.

## What the pilot covers

- Configure and operate a local Odoo Community ERP for procurement, inventory, sales, CRM and supported invoicing workflows.
- Build a justified Odoo addon and API-based integration.
- Load a separate analytical PostgreSQL warehouse, model data with dbt and validate reporting with Power BI.

The clean pilot received 10 units, delivered 2 net and retained 8 in stock. The USD 955.62 vendor bill and USD 256.80 net customer total reconciled across the ERP, warehouse and report.

## Start here

For project context and task-specific reading guidance, see [REPO_CONTEXT.md](REPO_CONTEXT.md).

- [Current state](CURRENT_STATE.md) — confirmed status, approval boundaries and next work.
- [Working rules](AGENTS.md) — documentation and development governance.
- [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) — planned epics, tasks and subtasks (workspace access required).

- [Project specification](PROJECT_SPEC.md) — approved pilot and requirements.
- [Architecture](ARCHITECTURE.md) — design, feasibility evidence and runtime candidates.
- [Roadmap](ROADMAP.md) — phase sequence, gates and next work.
- [Decisions](DECISIONS.md) — confirmed owner choices versus proposals.
- [Development environment](docs/environment.md) — global tools and deferred setup.

To reproduce the pilot, start with the [clean-clone guide](docs/release.md#reproduce-the-pilot). To inspect the report, open the [Power BI project](bi/README.md).

## Documentation conventions

This project adopts [AI Repository Context](https://github.com/angel-wm/ai-repository-context) v0.1 for progressive context loading and [Repository Documentation Readability](https://github.com/angel-wm/repository-documentation-readability) for presentation. Both are maintained by angel-wm. The readability skill is installed locally under `.agents/skills/repository-documentation-readability/`.

The owner explicitly declined Codex Harness; it is not installed. See [decisions](DECISIONS.md).

## License

Original EnterpriseFlow material is available under the [MIT License](LICENSE), subject to the component notices below.

- The Odoo purchase justification addon uses [LGPL-3.0](odoo/addons/enterpriseflow_purchase_control/LICENSE-NOTICE.md).
- The imported documentation readability skill and AI Repository Context convention retain their CC0 1.0 terms. See the [upstream references](AGENTS.md#documentation).
