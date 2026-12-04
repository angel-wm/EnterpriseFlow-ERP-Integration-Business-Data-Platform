# EnterpriseFlow — ERP Integration & Business Data Platform

EnterpriseFlow traces a synthetic distribution workflow from Odoo purchasing and fulfillment to a PostgreSQL analytical warehouse and Power BI.

**Status: Phase 8, release candidate.** The pilot was reproduced from a clean clone, including extraction recovery and Power BI refresh. See the [release guide](docs/release.md) and [validation results](docs/validation/phase-8.md).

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
