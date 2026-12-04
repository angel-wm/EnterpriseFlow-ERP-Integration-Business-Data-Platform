# Analytical warehouse

The dbt project builds the analytical models from the local [Odoo landing database](../integration/README.md). The database runs separately from the operational ERP.

## Build locally

Follow the integration guide to start PostgreSQL and load the synthetic pilot. From the repository root, run these commands in PowerShell using the global uv-managed dbt Core installation.

```powershell
& ./warehouse/setup-local.ps1
& ./warehouse/run-dbt.ps1 debug
& ./warehouse/run-dbt.ps1 build --vars '{validate_pilot: true}'
```

The `validate_pilot` flag adds assertions for the approved pilot balances and amounts. Use `& ./warehouse/run-dbt.ps1 build` for subsequent synthetic scenarios with different expected totals.

For a parallel local environment, set `ENTERPRISEFLOW_ODOO_URL` and `ENTERPRISEFLOW_LANDING_PORT` to the same values used by the integration before building. The raw source key includes the Odoo URL and database name.

## Schemas and access

| Schema | Purpose |
| --- | --- |
| `raw` | Odoo projections and extraction state owned by the landing integration. |
| `staging` | Typed projections of visible source records. |
| `intermediate` | Warehouse location hierarchy and signed posted financial documents. |
| `analytics` | Six dimensions, five fact tables and the inventory balance mart. |

The `enterpriseflow_dbt` role reads the source projection and builds the three dbt schemas. Use `enterpriseflow_analytics_reader` for reporting against `enterpriseflow_landing` on `127.0.0.1:55432`. Setup creates local passwords under the ignored `infrastructure/secrets/` directory.

The repository defines `enterpriseflow-dbt` in `.codex/config.toml`. After building the warehouse, reopen the project in Codex Desktop so it loads the new configuration. The server uses the reader profile and exposes model listing, details and lineage. See [Phase 6 results](../docs/validation/phase-6.md).
