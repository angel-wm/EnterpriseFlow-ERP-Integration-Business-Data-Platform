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
| Last Completed Work | [CURRENT_STATE.md](CURRENT_STATE.md); use the last-completed-phase declaration | Recorded completion; phase evidence not documented yet | Latest completion matters |
| Planned Work | [CURRENT_STATE.md](CURRENT_STATE.md#planned-work) links to Jira backlog | Recorded planned work, not authorization | Planning |
| Architecture | [README.md](README.md#intended-scope); formal architecture not documented | Proposed direction only | Architecture or affected changes |
| Decisions | [AGENTS.md](AGENTS.md) records bootstrap rules; formal decision log not documented | Bootstrap governance only | Rationale or governance |
| Validation / Evidence | [CURRENT_STATE.md](CURRENT_STATE.md#implementation-and-evidence); runtime evidence not documented | Recorded evidence availability | Review and audit |

## Loading rules

- Read applicable repository guidance, this map and task-required sources. Preserve approval rules.
- State: read current state and relevant work records; expand to completion only if useful.
- Review: select the phase from current state; read its scope and evidence, expanding to architecture, decisions or code when available.
- Plan: read state, planned work and work-model rules; add predecessor closeout and dependencies when available.
- Architecture: read intended scope and later formal architecture; distinguish proposed from implemented.
- History: use recorded decision sources; if none is maintained for the topic, report **Not documented**.
- Evidence: select phase and baseline; follow only relevant evidence references.
- Resolve links relative to this map; a directory never means read every file.
- Apply topic authority to conflicts, report unresolved disagreement and identify inaccessible sources. Do not silently substitute summaries.
- Use **None** for explicitly recorded absence, **Not documented** for absent maintained sources and **Unknown** for facts not established.
- Stop when sources support an answer or identify a specific gap. Update the map for changed locations, authority or reading rules; update routine state in its native source.
