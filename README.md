# EnterpriseFlow — ERP Integration & Business Data Platform

EnterpriseFlow is a planned portfolio project for ERP implementation, business process integration and enterprise data engineering using a fictional distribution company.

**Status: PRE-PROJECT.** Planning backlog exists; the formal design and implementation have not been approved. No ERP environment, transactions, addon, pipeline, warehouse or report is implemented.

## Intended scope

- Configure and operate a local Odoo Community ERP for procurement, inventory, sales, CRM and supported invoicing workflows.
- Build a justified Odoo addon and API-based integration.
- Load a separate analytical PostgreSQL warehouse, model data with dbt and validate reporting with Power BI.

These are proposed directions, not implementation claims. Version-specific Community capabilities, API access, financial features and cost assumptions must be verified in Phase 0.

## Start here

For project context and task-specific reading guidance, see [REPO_CONTEXT.md](REPO_CONTEXT.md).

- [Current state](CURRENT_STATE.md) — confirmed status, approval boundaries and next work.
- [Working rules](AGENTS.md) — documentation and development governance.
- [Jira backlog](https://angel231995.atlassian.net/browse/EFLOW) — planned epics, tasks and subtasks (workspace access required).

There is no executable quick start yet.

## Documentation conventions

This project adopts [AI Repository Context](https://github.com/angel-wm/ai-repository-context) v0.1 for progressive context loading and [Repository Documentation Readability](https://github.com/angel-wm/repository-documentation-readability) for presentation. Both are maintained by angel-wm. The readability skill is installed locally under `.agents/skills/repository-documentation-readability/`.

The Codex Harness is not installed; adoption is pending an owner decision.
