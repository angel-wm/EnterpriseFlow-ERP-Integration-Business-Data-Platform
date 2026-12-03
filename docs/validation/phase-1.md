# Phase 1 infrastructure validation

## Reproducible startup

Verified on 2026-12-03 from the EnterpriseFlow workspace with Docker Engine 29.10.1, Compose 5.8.1 and WSL 2. See the [local ERP setup](../../infrastructure/README.md) for the pinned images, setup commands and local secret paths.

| Check | Observed result |
| --- | --- |
| Compose configuration | The setup profile passed `docker compose config --quiet`. |
| Initial setup | PostgreSQL 18.7 Bookworm initialized the application-owned database. Odoo 19.0-20261123 initialized with demo data disabled and applied a generated administrator password. Running the setup job again reused the existing database. A separate Compose project with new volumes also reached the login form. |
| Access from Windows | Both containers reported healthy. The Odoo login form returned HTTP 200 through `127.0.0.1:8069`. PostgreSQL used the internal network without a host port. |
| Persistence | Wrote a synthetic marker through the Odoo ORM, recreated both containers, then read and removed the marker. The login form returned HTTP 200 after recreation. |

The first topology put Odoo only on the internal network, which prevented the host port from working in Docker Desktop. The Compose baseline gives Odoo a web network for its loopback port and keeps PostgreSQL on the internal network.

## Remaining validation

Configure the Nexus Distribution company and applicable Community modules. Demonstrate restricted JSON-2 access, backup and restore, and project-specific MCP inspection before Phase 1 acceptance.
