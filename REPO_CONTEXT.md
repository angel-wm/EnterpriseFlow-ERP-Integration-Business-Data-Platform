# Repository context

## Project

- Project: EnterpriseFlow — ERP Integration & Business Data Platform.
- Convention version: **0.1**.
- Description: [README.md](README.md).
- Work Unit: phase; Jira tasks and subtasks track work within phases.
- Work Model: [AGENTS.md](AGENTS.md) defines phase gates and Kanban tracking.

## Published state

Publication/handoff source: [CURRENT_STATE.md](CURRENT_STATE.md), interpreted within the retrieved repository snapshot.
Repository/ref: [EnterpriseFlow repository](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform), default branch `main`.

Remote readers describe only the published snapshot retrieved; unseen local work is **Unknown**. Unclear provenance does not establish publication. Local readers distinguish working changes, commits and publication evidence; clean or committed does not mean published. Report the visible snapshot and qualify cached remote comparisons.

## Source map

| Topic / purpose | Source | Authority | Read when |
| --- | --- | --- | --- |
| State / Current Work | [CURRENT_STATE.md](CURRENT_STATE.md); use the active-phase declaration | Technical state and approval boundaries | State or work selection |
| Last Completed Work | [CURRENT_STATE.md](CURRENT_STATE.md); use the last-completed-phase declaration | Recorded phase completion; no completed phase | Latest completion matters |
| Planned Work | [ROADMAP.md](ROADMAP.md); Jira backlog linked there | Recorded planned work, not authorization | Planning |
| Scope / requirements | [PROJECT_SPEC.md](PROJECT_SPEC.md) | Approved Phase 0 design | Scope or feasibility |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) | Approved design and runtime candidates | Architecture or affected changes |
| Decisions | [DECISIONS.md](DECISIONS.md) | Confirmed owner choices and explicitly unapproved proposals | Rationale or governance |
| Environment | [docs/environment.md](docs/environment.md) | Tool scope and deferred setup plan | Setup, dependencies or MCPs |
| Analytical warehouse | [Runbook](warehouse/README.md), [dbt project](analytics/dbt/dbt_project.yml) | Database roles, model layers and build commands | Warehouse changes and BI integration |
| Business intelligence | [Power BI runbook](bi/README.md), [report project](bi/EnterpriseFlow.pbip) | Semantic model, KPI definitions, report and refresh instructions | BI changes and pilot reporting |
| Release and reproduction | [Release candidate](docs/release.md), [Phase 8 results](docs/validation/phase-8.md) | Clean-clone instructions, CI scope, recovery evidence and release gate | Portfolio review or reproducibility |
| Validation / Evidence | [Bootstrap](docs/validation/bootstrap.md), [Phase 1](docs/validation/phase-1.md), [Phase 2](docs/validation/phase-2.md), [Phase 3](docs/validation/phase-3.md), [Phase 4](docs/validation/phase-4.md), [Phase 5](docs/validation/phase-5.md), [Phase 6](docs/validation/phase-6.md), [Phase 7](docs/validation/phase-7.md) | Workstation, ERP, integration, warehouse and BI evidence by phase | Review and audit |

## Loading rules

- Read applicable repository guidance, this map and task-required sources. Preserve approval rules.
- State: read current state and relevant work records; expand to completion only if useful.
- Review: select the phase from current state; read its scope and evidence, expanding to architecture, decisions or code when available.
- Plan: read state, planned work and work-model rules; add predecessor closeout and dependencies when available.
- Architecture: read the specification and architecture. Check runtime evidence before treating a candidate as deployed.
- History: use recorded decision sources; if none is maintained for the topic, report **Not documented**.
- Evidence: select phase and baseline; follow only relevant evidence references.
- Resolve links relative to this map; a directory never means read every file.
- Apply topic authority to conflicts, report unresolved disagreement and identify inaccessible sources. Do not silently substitute summaries.
- Use **None** for explicitly recorded absence, **Not documented** for absent maintained sources and **Unknown** for facts not established.
- Stop when sources support an answer or identify a specific gap. Update the map for changed locations, authority or reading rules; update routine state in its native source.
