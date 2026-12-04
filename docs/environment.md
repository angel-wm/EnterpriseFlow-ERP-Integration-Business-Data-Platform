# Development environment

This guide describes the Windows workstation baseline and phase-specific setup plan. See [bootstrap evidence](validation/bootstrap.md) for actual reported results. Do not reinstall working software, upgrade versions indiscriminately, or add a separate Codex CLI.

## Global baseline

Windows PowerShell, Git/GitHub CLI, VS Code, Python, uv/uvx, Node, PNPM, Docker Desktop/Compose/WSL 2, native PostgreSQL client/server, pgAdmin, Power BI Desktop and Codex Desktop are available. dbt Core with PostgreSQL adapter is installed as one global uv-managed tool. Use PNPM for JavaScript; use uv for Python tools and locked project environments.

From PowerShell, verify:
```powershell
git --version
gh --version
pnpm --version
uv tool list
dbt --version
psql --version
docker version
docker compose version
wsl --list --verbose
```

PNPM executable directory: `$env:LOCALAPPDATA\pnpm\bin`. PNPM_HOME: `$env:LOCALAPPDATA\pnpm`. PostgreSQL client directory: `C:\Program Files\PostgreSQL\18\bin`. These were added to the user PATH; no need to repeat. Codex CLI is not required. If Docker engine is unavailable, start Docker Desktop then retry; it is already installed.

## MCP scope and lifecycle

| Server | Scope | Candidate/source | Readiness |
| --- | --- | --- | --- |
| Power BI Modeling | User-global | [Microsoft](https://github.com/microsoft/powerbi-modeling-mcp) | Connected to Power BI Desktop 2.160.1151.0 and executed the pilot DAX checks against the refreshed local model. See [Phase 7 validation](validation/phase-7.md). |
| Playwright | User-global | [Microsoft](https://github.com/microsoft/playwright-mcp) | Edge channel read a local test page |
| PostgreSQL | User-global | [Microsoft](https://github.com/microsoft/postgres-mcp) | Listed profiles. Database connection deferred |
| Context7 | User-global | [Upstash](https://github.com/upstash/context7) | Resolved a library and returned documentation |
| Odoo | EnterpriseFlow | [mcp-server-odoo](https://github.com/ivnvxd/mcp-server-odoo) 0.9.0 | Codex Desktop loaded both allowed read tools and used them to read through JSON-2 |
| dbt | EnterpriseFlow | [dbt Labs](https://github.com/dbt-labs/dbt-mcp) | Project-local configuration with dbt MCP 2.10.3 and a read-only profile. See the [warehouse runbook](../warehouse/README.md). |

Global configuration lives in `$HOME\.codex\config.toml` (or CODEX_HOME). Existing Excel, Tableau, Penpot and node_repl entries should be preserved. Playwright and PostgreSQL were added using cmd.exe and PNPM dlx; Context7 used setup assistant. A registration is not proof of working service. Restart Codex Desktop and check actual tool discovery and non-mutating calls. Do not print or commit global config, API keys, connection strings or tokens.

Project-specific configuration lives in `.codex/config.toml` in the trusted repository. The dbt MCP launcher uses uvx, resolves the existing global dbt executable and points it to the local `analytics/dbt` project and profiles. The warehouse builder and reader use credentials stored outside Git.

## Deferred setup

Phase 1 local stack instructions are in [local ERP setup](../infrastructure/README.md). Results are in [Phase 1 validation](validation/phase-1.md).

| Phase | Ticket | Work |
| --- | --- | --- |
| 1 | [EFLOW-36](https://angel231995.atlassian.net/browse/EFLOW-36), [EFLOW-60](https://angel231995.atlassian.net/browse/EFLOW-60) | Pin compatible Odoo/PostgreSQL, Compose, local Odoo MCP, test global ERP inspection MCPs |
| 2 | [EFLOW-61](https://angel231995.atlassian.net/browse/EFLOW-61) | uv-managed Python environment, Faker, NumPy, pytest/Ruff as justified; lock dependencies |
| 5 | [EFLOW-62](https://angel231995.atlassian.net/browse/EFLOW-62) | HTTP client, database driver, integration/test dependencies |
| 6 | [EFLOW-63](https://angel231995.atlassian.net/browse/EFLOW-63) | Reuse global dbt, record compatible versions and configure local dbt MCP, dbt debug and build checks |
| 7 | [EFLOW-64](https://angel231995.atlassian.net/browse/EFLOW-64) | Power BI warehouse connection and modeling MCP validation |

Do not remove existing Docker volumes or run blanket prune commands. Existing PostgreSQL 18.7 Bookworm is a candidate; pgvector 17 retained for other projects. Existing dbt tool has PostgreSQL adapter only; GridPulse has different pinned BigQuery requirements and must not be silently changed. If dbt global version is incompatible, discuss an isolated alternative rather than modifying unrelated projects.

## Resume from Codex Desktop

Open the local EnterpriseFlow folder (after pulling main), read AGENTS.md, REPO_CONTEXT.md and CURRENT_STATE.md, then only task-relevant sources. Review the environment audit and Phase 0 drafts before making changes. Do not install Odoo or local MCPs early.
