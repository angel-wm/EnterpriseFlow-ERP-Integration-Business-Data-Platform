# Roadmap

**Phase acceptance criteria approved on 2026-12-03.** Jira tracks the existing nine epics, 21 tasks and 34 subtasks. The repository is authoritative for technical state and evidence. See [current state](CURRENT_STATE.md).

## Phase acceptance criteria

| Phase | Jira epic | Deliverable / gate |
| --- | --- | --- |
| 0 — Formal design | [EFLOW-1](https://angel231995.atlassian.net/browse/EFLOW-1) | Publish the setup evidence, scope, feasibility, architecture, decisions and phase acceptance checks. Record explicit owner acceptance of the design. |
| 1 — ERP infrastructure | [EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2) | Start from versioned Compose, persist a test record across restart and restore it from backup. Verify ERP MCP discovery and show a restricted API identity can read an allowed model and is denied a forbidden operation. Record exact image versions and any blocking limitations. |
| 2 — Master data | [EFLOW-3](https://angel231995.atlassian.net/browse/EFLOW-3) | Reproduce fixture counts and stable keys from the same seed using the uv lockfile. Import twice with zero duplicate keys and zero orphaned references. |
| 3 — Business processes | [EFLOW-4](https://angel231995.atlassian.net/browse/EFLOW-4) | Execute the manual pilot, then replay synthetic transactions. Reconcile 8 ending units, 2 net delivered units and invoices and credits to the cent. Record partial receipts and returns. |
| 4 — ERP customization | [EFLOW-5](https://angel231995.atlassian.net/browse/EFLOW-5) | Record the business gap before implementing one addon. Verify install, upgrade, authorized and denied actions and the affected standard workflow. If the gap is absent, obtain an explicit scope decision. |
| 5 — API integration | [EFLOW-6](https://angel231995.atlassian.net/browse/EFLOW-6) | Compare a full load with incremental extraction. Replay a window and recover from an injected failure with zero missing or duplicate source keys. Verify changes recorded at an identical timestamp and document archive/deletion behavior. |
| 6 — Warehouse/modeling | [EFLOW-7](https://angel231995.atlassian.net/browse/EFLOW-7) | Build dimensional models on separate analytical PostgreSQL with compatible dbt. Pass grain, relationship and required-field tests and match the pilot quantities and posted USD totals. Verify the project-local dbt MCP. |
| 7 — BI | [EFLOW-8](https://angel231995.atlassian.net/browse/EFLOW-8) | Refresh the Power BI model and match the approved pilot KPI results to the dbt outputs before and after filters. Record refresh and source-to-report checks. |
| 8 — Validation/release | [EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9) | Reproduce the pilot from a clean clone, repeat a recovery scenario, pass CI, validate the [expanded portfolio dataset](PROJECT_SPEC.md#phase-8-portfolio-dataset) and publish release evidence after owner sign-off. |

## Phase rules

Codex records the inputs, expected result, observed result and limitations for each applicable check in the repository and links the evidence from Jira. The owner accepts each completed phase and resolves any proposed scope change before the next phase starts.

Use phase-based, solo Kanban work tracking; no mandatory Scrum or harness. Prefer one active task at a time; actual board WIP configuration is not changed. Start Phase 0 only with owner authorization; no Phase 1 implementation before Phase 0 approval. Before each subsequent phase, record predecessor evidence, limitations and owner acceptance. Jira status alone never authorizes implementation.

## Release closure

The [regional history validation](docs/validation/phase-8.md#regional-profiles-and-sidebar-layout) records the reconciled 24 months for [EFLOW-65](https://angel231995.atlassian.net/browse/EFLOW-65). The [portfolio release](docs/release.md) is published in private GitHub. The owner approved and closed [Phase 8](https://angel231995.atlassian.net/browse/EFLOW-9) on 2026-12-05. [EFLOW-54](https://angel231995.atlassian.net/browse/EFLOW-54) records the approval.
