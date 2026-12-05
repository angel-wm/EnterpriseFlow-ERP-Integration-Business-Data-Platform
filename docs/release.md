# EnterpriseFlow portfolio release candidate

EnterpriseFlow traces a synthetic distributor's operations from Odoo through API extraction, PostgreSQL, dbt and Power BI. The candidate includes the [validated 24-month regional history](validation/phase-8.md#regional-profiles-and-sidebar-layout) and the [five-page gallery of the owner-accepted dashboard](../bi/README.md#portfolio-report-pages). Private repository publication is tracked in [EFLOW-29](https://angel231995.atlassian.net/browse/EFLOW-29).

## Reproduce the pilot

Run from the root of a clean clone on Windows with Docker Desktop in Linux-container mode, PowerShell, uv, PostgreSQL client tools, dbt Core with the PostgreSQL adapter, and Power BI Desktop. The [environment guide](environment.md) records verified tool versions. Follow each step after the previous one succeeds.

1. To run alongside an existing installation, choose unused loopback ports and a distinct Compose project name. Set the variables in the same PowerShell session for the entire run.

   ```powershell
   $env:COMPOSE_PROJECT_NAME = 'enterpriseflow-release-check'
   $env:ENTERPRISEFLOW_ODOO_PORT = '18069'
   $env:ENTERPRISEFLOW_ODOO_URL = 'http://127.0.0.1:18069'
   $env:ENTERPRISEFLOW_LANDING_PORT = '55483'
   ```

2. Follow [Local ERP setup](../infrastructure/README.md) through company configuration. Then [install the purchase justification addon and enable the company policy](validation/phase-4.md#install-and-enable) in the isolated Odoo instance.
3. Generate and import the synthetic data, then run and reconcile the purchasing, transfer, sales and return workflows.

   ```powershell
   uv sync --project simulation --locked --no-python-downloads
   & ./simulation/import-master-data.ps1
   & ./simulation/import-master-data.ps1 -VerifyOnly
   & ./simulation/run-business-pilot.ps1 -Stage all
   ```

4. Follow the [integration runbook](../integration/README.md) to create the restricted JSON-2 identity, extract the data and compare it with Odoo. Use the [warehouse runbook](../warehouse/README.md) to build and test the analytical models.
5. Follow the [Power BI runbook](../bi/README.md). Before refresh, set the **Warehouse Server** parameter to the isolated loopback address and port. Run the DAX checks with `IncludeAuditHistory` set to `FALSE()` for the fresh ERP.

## Load the portfolio catalog

Use a separate Odoo instance with a Compose project named `enterpriseflow-portfolio` and an unused loopback port, such as `18079`. Set `COMPOSE_PROJECT_NAME` and `ENTERPRISEFLOW_ODOO_PORT` before following [Local ERP setup](../infrastructure/README.md) through company configuration. Then run the catalog import and verification from the repository root.

```powershell
& ./simulation/import-portfolio-master-data.ps1
& ./simulation/import-portfolio-master-data.ps1 -VerifyOnly
```

Use the same seed when repeating the import. The report includes counts and a fingerprint of the Odoo record IDs. Customer service areas and warehouse assortment stay in the fixture for use by the transaction simulator. The catalog import creates the master data without opening balances or transactions.

## Run the representative month

Use the isolated catalog-only Odoo instance to create the month. Run the same command again to reconcile the existing month. Choose a different fresh Compose instance to test another plan.

```powershell
& ./simulation/run-portfolio-month.ps1 -Month 2026-11
```

For a separate landing database, set `COMPOSE_PROJECT_NAME`, `ENTERPRISEFLOW_LANDING_PORT`, `ENTERPRISEFLOW_ODOO_URL` and `ENTERPRISEFLOW_ODOO_KEY_FILE`. For example, use `enterpriseflow-portfolio-landing`, `55484`, `http://127.0.0.1:18079` and `portfolio-odoo-key.txt` respectively. The Odoo key filename selects a separate file in the ignored secrets directory.

```powershell
& ./integration/setup-local.ps1 -OdooComposeProject enterpriseflow-portfolio
uv run --project integration --locked python integration/extract.py full
uv run --project integration --locked python integration/extract.py verify
& ./warehouse/setup-local.ps1
& ./warehouse/run-dbt.ps1 build
```

Point a copy of the Power BI report at the isolated landing port using **Warehouse Server**. Compare it with the [representative-month results](validation/phase-8.md#representative-portfolio-month-on-2026-12-04).

## Build the 24-month history

Start a fresh catalog-only stack named `enterpriseflow-portfolio-history`. Choose a separate Odoo port such as `18080`. Run the history from December 2024 through November 2026. The generator commits each month after checking stock continuity and financial amounts. Rerun with the same seed and dates to resume from the last committed month.

Set `$historyEvidencePath` to an absolute path in an existing writable directory outside the repository. Use a different evidence file for each scenario.

```powershell
& ./simulation/import-portfolio-master-data.ps1 -ComposeProject enterpriseflow-portfolio-history
& ./simulation/run-portfolio-history.ps1 | Tee-Object -FilePath $historyEvidencePath
```

To reproduce the differentiated warehouse profiles, install and enable the purchase justification addon on a separate catalog-only project, for example `enterpriseflow-portfolio-profiles`. Import the same master data, then pass `-ComposeProject enterpriseflow-portfolio-profiles -WarehouseProfiles` to the history script. Keep the separate Odoo source, landing database and monthly evidence file together. Use the same policy flag when resuming.

Use a separate landing project and source key, such as `enterpriseflow-portfolio-history-landing`, port `55485` and `portfolio-history-odoo-key.txt`. After extraction and dbt, compare each warehouse month against the Odoo evidence.

```powershell
& ./warehouse/reconcile-portfolio-history.ps1 -OdooResults $historyEvidencePath
```

Refresh Power BI against that landing port after dbt builds the analytics tables and the monthly reconciliation passes. **Calendar** reads `analytics.dim_date`. If Power BI reports that its key did not match any rows, check that dbt built that table on the report's configured server. Compare [the history DAX results](../bi/validate-portfolio-history.dax) with the monthly reconciliation.

## What the release demonstrates

- A synthetic purchase of 10 units, a transfer between warehouses, 3 units shipped and 1 returned. The final stock is 6 at WH and 2 at NX2.
- A vendor bill of USD 955.62 and net customer invoices and credits of USD 256.80 including tax, reconciled in the warehouse and Power BI.
- Read-only access for extraction and reporting, incremental retry after an interrupted write, and a versioned Power BI project with source-to-report checks.

The local pilot uses one stocked SKU and a small number of transactions. It covers synthetic financial documents and manual payment simulations. Banking, electronic tax submission and production scheduling are outside the pilot scope. The report opens locally with an empty cache until refreshed. GitHub Actions checks source files, tests and Compose definitions. Desktop refresh and recovery require the local stack.

## Release notes for owner review

[Five portfolio report pages](../bi/README.md#portfolio-report-pages) · [Clean-clone validation](validation/phase-8.md)

The first portfolio release packages the Odoo setup, synthetic data and process simulator, purchase justification addon, JSON-2 extraction, PostgreSQL and dbt warehouse, and Power BI report. The reproduction guide and validation evidence accompany the release. Local credentials, database volumes and data caches stay on the workstation.

The editable Power BI project and all five final screenshots use English report labels and portfolio names without the source prefix. The screenshots show the 24-month regional history loaded in Power BI Desktop. Release publication and final owner sign-off are tracked in [EFLOW-29](https://angel231995.atlassian.net/browse/EFLOW-29) and [EFLOW-54](https://angel231995.atlassian.net/browse/EFLOW-54).
