# Decisions

## Confirmed owner decisions — 2026-12-03

| ID | Decision | Rationale |
| --- | --- | --- |
| D-001 | No Codex Harness | Owner explicitly declined; use existing repository guidance and Jira |
| D-002 | Use existing Codex Desktop, no separate CLI installation | Avoid duplicate installation; configure MCP through TOML/UI |
| D-003 | PNPM rather than npm/npx; uv for Python | Owner preference, isolated reusable tooling |
| D-004 | dbt Core globally available; dbt MCP project-local | Reuse CLI without exposing unrelated project contexts |
| D-005 | Odoo MCP project-local; Power BI, Playwright, PostgreSQL and Context7 MCPs user-global | Shared inspection tools, project-specific service configuration |
| D-006 | Keep existing Docker Desktop and PostgreSQL installation | Reuse working tools; selective image cleanup completed, preserve existing volumes |
| D-007 | Adopt AI Repository Context v0.1 and full Repository Documentation Readability skill | Durable cross-tool context and readable documentation |
| D-008 | Accept the Nexus Distribution pilot in USD with synthetic invoicing and credit notes | Gives purchasing, inventory, sales and finance a shared scenario with traceable results. Manual payments are optional. See [MVP](PROJECT_SPEC.md#mvp-to-validate) |
| D-009 | Approve the complete Phase 0 design and authorize Phase 1 | Owner accepted the scope, architecture, exclusions and [phase acceptance criteria](ROADMAP.md#phase-acceptance-criteria) on 2026-12-03. Pinning the infrastructure versions follows runtime verification |
| D-010 | Accept the Phase 1 infrastructure and authorize Phase 2 | Owner accepted the [local ERP evidence](docs/validation/phase-1.md) on 2026-12-03. Phase 2 prepares and validates synthetic master data in the existing stack |
| D-011 | Accept Phase 2 synthetic master data | Owner accepted the [master-data evidence](docs/validation/phase-2.md) on 2026-12-03. The pilot data is available for Phase 3 when authorized |
| D-012 | Accept Phase 3 business workflows and authorize Phase 4 | Owner accepted the [workflow evidence](docs/validation/phase-3.md) on 2026-12-03 once all tasks and subtasks were verified as complete |
| D-013 | Accept Phase 4 purchase justification and authorize Phase 5 | Owner accepted the [addon and regression evidence](docs/validation/phase-4.md) on 2026-12-03 |
| D-014 | Accept Phase 5 API integration and authorize Phase 6 | Owner accepted the [extraction and recovery evidence](docs/validation/phase-5.md) on 2026-12-03 |
| D-015 | Accept Phase 6 analytical warehouse and authorize Phase 7 | Owner accepted the [dbt and warehouse evidence](docs/validation/phase-6.md) on 2026-12-03 |
| D-016 | Accept Phase 7 Power BI and authorize Phase 8 | Owner accepted the [report refresh and reconciliation evidence](docs/validation/phase-7.md) on 2026-12-03 |

D-001 corresponds to [EFLOW-34](https://angel231995.atlassian.net/browse/EFLOW-34). D-002–D-006 are reflected in [environment](docs/environment.md). D-008 records acceptance of the [EFLOW-10](https://angel231995.atlassian.net/browse/EFLOW-10) scope. D-009 records [EFLOW-35](https://angel231995.atlassian.net/browse/EFLOW-35).

## Portfolio scope — 2026-12-04

**D-017 — Start the synthetic-history expansion within Phase 8.** Keep the accepted pilot as the regression baseline and build the portfolio dataset in an isolated environment. Use the [portfolio targets and acceptance checks](PROJECT_SPEC.md#phase-8-portfolio-dataset) for [EFLOW-65](https://angel231995.atlassian.net/browse/EFLOW-65). Select the history window after the representative-month benchmark. Publish the editable Power BI project and one current screenshot per page in the private GitHub repository after owner review.

**D-018 — Confirm 24 months for the portfolio release.** Use the representative-month benchmark to size and verify load batches. [EFLOW-68](https://angel231995.atlassian.net/browse/EFLOW-68) tracks generation and reconciliation of the 24-month history and the final dashboard review.

## Portfolio release approval — 2026-12-05

**D-019 — Accept Phase 8 and close the portfolio release.** The owner approved the complete [Phase 8 release](docs/validation/phase-8.md#final-owner-approval-on-2026-12-05), including the reproduction guide, documented scope and validation evidence. The approved snapshot is [`430bb1f`](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/commit/430bb1feddf4b7b152fa62bd474f2db473cf9ce2) in the private repository. [EFLOW-54](https://angel231995.atlassian.net/browse/EFLOW-54) tracks the sign-off, and [EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9) tracks phase closure.

## Technical candidates and constraints

- Trial Odoo Community 19 with PostgreSQL 18.7 in Phase 1. Use a separate PostgreSQL instance for the warehouse. The [source evidence and runtime checks](ARCHITECTURE.md#eflow-31-feasibility-evidence) determine whether to pin the pair.
- Use seeded Faker and NumPy for the simulation. Evaluate the proposed 24-month history and record volume after measuring the pilot.
- API extraction using supported endpoints, incremental write_date/ID checkpoint if supported, separate analytical warehouse, dbt dimensional models and Power BI.
- Phase 4 selected a company policy that requires a tracked purchase justification, including below Odoo's native approval threshold. The [addon evidence](docs/validation/phase-4.md) records the verified gap and preserves the native buyer and manager workflow.
- Zero additional cost target; no Kafka/Spark/Airflow/cloud in initial scope.
- Keep installed dbt Core v1.12.8 as baseline candidate; CLI reports v2 available. Evaluate compatibility and any upgrade during design; no automatic migration.

See [specification](PROJECT_SPEC.md) and [architecture](ARCHITECTURE.md). Record runtime evidence and the selected versions as each implementation phase validates its candidates.
