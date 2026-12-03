# Phase 1 infrastructure validation

The owner accepted Phase 1 on 2026-12-03 in [EFLOW-2](https://angel231995.atlassian.net/browse/EFLOW-2) and authorized Phase 2. See [D-010](../../DECISIONS.md).

## Reproducible startup

Verified on 2026-12-03 from the EnterpriseFlow workspace with Docker Engine 29.10.1, Compose 5.8.1 and WSL 2. See the [local ERP setup](../../infrastructure/README.md) for the pinned images, setup commands and local secret paths.

| Check | Observed result |
| --- | --- |
| Compose configuration | The setup profile passed `docker compose config --quiet`. |
| Initial setup | PostgreSQL 18.7 Bookworm initialized the application-owned database. Odoo 19.0-20261123 initialized with demo data disabled and applied a generated administrator password. Running the setup job again reused the existing database. A separate Compose project with new volumes also reached the login form. |
| Access from Windows | Both containers reported healthy. The Odoo login form returned HTTP 200 through `127.0.0.1:8069`. PostgreSQL used the internal network without a host port. |
| Persistence | Wrote a synthetic marker through the Odoo ORM, recreated both containers, then read and removed the marker. The login form returned HTTP 200 after recreation. |

The first topology put Odoo only on the internal network, which prevented the host port from working in Docker Desktop. The Compose baseline gives Odoo a web network for its loopback port and keeps PostgreSQL on the internal network.

## Company, recovery and inspection

| Check | Observed result on 2026-12-03 |
| --- | --- |
| Company and modules | Configured Nexus Distribution in Panama. Installed CRM, Sales, Inventory, Purchase, Invoicing and the Panama localization. The localization selected PAB during installation. Reapplied USD while the company had zero posted entries and verified the same company and currency in the restored copy. |
| Database privileges | PostgreSQL reported that the Odoo role had none of superuser, create database, create role and replication privileges. |
| JSON-2 | The restricted integration user received HTTP 200 for reading Panama in `res.country` and HTTP 403 for reading `res.users`. A request without an API key returned HTTP 401. The temporary key was revoked. |
| Backup and restore | Captured a PostgreSQL dump and filestore archive while the web server was stopped. Restored both into fresh volumes in a separate Compose project and matched the contents of a synthetic attachment. The source resumed on its original volumes. |
| Playwright | A fresh isolated Edge session through Playwright MCP loaded the Odoo login page and located both login inputs. |
| Odoo MCP | Version 0.9.0 over stdio and JSON-2 read the Panama record with a restricted key. The standalone server advertised mutation tools in read mode and refused a create request. After restarting Codex Desktop, the project exposed only `search_records` and `get_record`. Both returned Panama (`PA`, record 172) from `res.country`. The identity's session metadata is unavailable because it has no access to `res.users`. |
| PostgreSQL MCP | The global tool is discoverable from bootstrap. The ERP database is on a private Docker network and has no host port. PostgreSQL verification used read-only inspection inside the database container. |
