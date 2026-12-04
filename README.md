# EnterpriseFlow — ERP Integration & Business Data Platform

EnterpriseFlow is a planned portfolio project for ERP implementation, business process integration and enterprise data engineering using a fictional distribution company.

**Status: Phase 7, business intelligence.** The Power BI report refreshes from the local analytical warehouse and reconciles the synthetic pilot. See the [Power BI project](bi/README.md) and [validation evidence](docs/validation/phase-7.md).

## Intended scope

- Configure and operate a local Odoo Community ERP for procurement, inventory, sales, CRM and supported invoicing workflows.
- Build a justified Odoo addon and API-based integration.
- Load a separate analytical PostgreSQL warehouse, model data with dbt and validate reporting with Power BI.

See the [Phase 1 evidence](docs/validation/phase-1.md) for verified capabilities and pending checks.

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

To run Odoo, follow the [local ERP setup](infrastructure/README.md). To resume work in Codex Desktop, start with the context map and current state.

## Documentation conventions

This project adopts [AI Repository Context](https://github.com/angel-wm/ai-repository-context) v0.1 for progressive context loading and [Repository Documentation Readability](https://github.com/angel-wm/repository-documentation-readability) for presentation. Both are maintained by angel-wm. The readability skill is installed locally under `.agents/skills/repository-documentation-readability/`.

The owner explicitly declined Codex Harness; it is not installed. See [decisions](DECISIONS.md).
