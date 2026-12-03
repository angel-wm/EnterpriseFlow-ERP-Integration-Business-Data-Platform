# Bootstrap validation

**Date:** 2026-12-03. Evidence source: owner-provided PowerShell transcripts and confirmations in planning conversation; these are recorded summaries, not independent workstation access or full runtime validation.

## Observed workstation inventory

| Tool | Reported version / evidence |
| --- | --- |
| PowerShell | 7.7.0 |
| Git / GitHub CLI | 2.56.1.windows.1 / 2.106.0 |
| VS Code | 1.149.0 |
| Python | Native 3.12.10 and 3.14.10; uv-managed 3.12.16, 3.13.14, 3.14.7 |
| uv / uvx | 0.13.12 |
| Node / PNPM | 26.14.0 / 12.23.0 on PATH (WinGet listed PNPM 12.25.1) |
| Docker Desktop / Engine / Compose | 4.101.0 / 29.10.1 / 5.8.1 |
| WSL | 3.0.5.0; Ubuntu and docker-desktop WSL 2 |
| PostgreSQL / pgAdmin | 18.7 / 9.19 |
| Power BI Desktop | 2.160.1151.0 |
| Codex Desktop | Existing MSIX runtime; separate CLI not on PATH and not needed |
| dbt Core / dbt-postgres | 1.12.8 / 1.11.0; verified global via uv tool list and dbt --version |

PNPM and psql PATH repairs were verified via version commands. dbt installed via uv as global tool with PostgreSQL adapter. NumPy is present in native Python but project dependencies are not installed. uv tool list contains dbt-core and rendercv. Earlier Python audit found a stale Chocolatey Python 3.13 shim and pip residue; neither blocks project, no cleanup claimed. Earlier local venv audit contained a syntax error and did not establish all past installations; GridPulse repository documents its own pinned dbt/BigQuery requirements.

## Docker after selective cleanup

Owner reported successful Docker commands, 15 images (1 active), 1 stopped container, 7 local volumes, 14 build-cache entries. docker system df reported images 1.847 GB, volumes 1.826 GB and cache 650.5 MB. Daycare images, postgres:16-alpine, postgres:17 and WM Portfolio verify images no longer listed. postgres:18.7-bookworm and pgvector/pgvector:pg17 retained. No volume deletion requested. Reported category totals are not a guarantee of physical disk reclamation.

## Repository and MCP evidence

Owner showed local repository with .git, .agents, README, AGENTS, CURRENT_STATE and REPO_CONTEXT. No .codex/config.toml existed; no Odoo image/container was listed. Local git origin/branch/clean state still needs a direct verification (git remote -v, git branch --show-current, git status). The remote RDR skill and AI context were published in bootstrap commit 083f3dd34fc6cf2851aaa6202a2022be9c7bcad1.

Global Codex config lists node_repl, powerbi-modeling, penpot, excel-mcp, tableau-desktop, playwright, postgres and context7. wm-portfolio has local Playwright/Penpot entries; leave untouched. No global dbt MCP registered; no EnterpriseFlow local Odoo/dbt MCP registered. No live MCP smoke-test result yet; registration is confirmed only. Context7 authentication result not independently established.

## Remaining checks

- EFLOW-56: verify origin, branch and local state after pull.
- EFLOW-57: environment inventory recorded; no unrelated upgrades.
- EFLOW-58: verify global MCP launch/discovery with safe read-only operations where available; database/ERP and BI connection tests deferred to relevant phases.
- EFLOW-59: Docker/WSL prerequisites evidenced; recheck compatible deployment versions in Phase 1.
- EFLOW-32/33: remote bootstrap evidence available; owner acceptance pending unless recorded in Jira.
- EFLOW-34: owner explicitly rejected Harness; see [decisions](../../DECISIONS.md).
- EFLOW-55: close bootstrap only when residual checks are recorded and owner accepts.

No runtime Odoo, simulator, addon, API pipeline, warehouse, dbt models or Power BI report has been implemented.
