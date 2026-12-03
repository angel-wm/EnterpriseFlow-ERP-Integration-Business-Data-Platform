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

D-001 corresponds to [EFLOW-34](https://angel231995.atlassian.net/browse/EFLOW-34). D-002–D-006 are reflected in [environment](docs/environment.md). These are owner tooling/governance decisions, not Phase 0 approval.

## Proposed technical decisions — not approved

- Local Odoo Community 19 candidate; PostgreSQL 18.7 candidate for independent ERP and warehouse containers sharing the image if compatible. Confirm version-specific API, licensing and accounting functionality.
- Python workflow simulation using seeded Faker and NumPy, 24 months and flexible several-hundred-thousand-record target; confirm scenario and performance before adopting.
- API extraction using supported endpoints, incremental write_date/ID checkpoint if supported, separate analytical warehouse, dbt dimensional models and Power BI.
- Procurement-control addon candidate only after validating native capability gap.
- Zero additional cost target; no Kafka/Spark/Airflow/cloud in initial scope.
- Keep installed dbt Core v1.12.8 as baseline candidate; CLI reports v2 available. Evaluate compatibility and any upgrade during design; no automatic migration.

See [specification](PROJECT_SPEC.md) and [architecture](ARCHITECTURE.md). Record official evidence and owner acceptance in Phase 0; preserve proposals as proposals until then.
