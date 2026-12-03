# Bootstrap validation

**Date:** 2026-12-03. The workstation inventory comes from owner-provided PowerShell transcripts. The repository and MCP checks below were run from the EnterpriseFlow workspace.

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

The clone had the expected HTTPS origin, context files and a clean `main` matching GitHub at `6eb0ce0` when checked in EFLOW-56. The RDR skill and AI context were published in [bootstrap commit 083f3dd](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/commit/083f3dd34fc6cf2851aaa6202a2022be9c7bcad1).

In [EFLOW-58](https://angel231995.atlassian.net/browse/EFLOW-58), Context7 returned documentation, PostgreSQL listed profiles and Power BI Modeling listed local instances. Playwright initially looked for Chrome. After adding the Edge channel to its global launcher, a fresh isolated MCP process read a local synthetic page. The PostgreSQL check did not connect to a database and the Power BI check returned zero open instances. EnterpriseFlow had no project-local MCP configuration at the checkpoint.

## Closeout and deferred checks

- [EFLOW-55](https://angel231995.atlassian.net/browse/EFLOW-55) closed with EFLOW-56, EFLOW-57 and EFLOW-58 in Done.
- EFLOW-59 rechecks Docker/WSL and deployment compatibility in Phase 1. Database, ERP and BI model connection tests belong to their corresponding phases.

No runtime Odoo, simulator, addon, API pipeline, warehouse, dbt models or Power BI report has been implemented.
