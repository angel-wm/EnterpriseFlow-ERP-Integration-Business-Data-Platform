# EnterpriseFlow portfolio release candidate

EnterpriseFlow follows a synthetic distribution transaction from Odoo through API extraction, PostgreSQL, dbt and Power BI. The portfolio release awaits owner approval.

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

## What the release demonstrates

- A synthetic purchase of 10 units, a transfer between warehouses, 3 units shipped and 1 returned. The final stock is 6 at WH and 2 at NX2.
- A vendor bill of USD 955.62 and net customer invoices and credits of USD 256.80 including tax, reconciled in the warehouse and Power BI.
- Read-only access for extraction and reporting, incremental retry after an interrupted write, and a versioned Power BI project with source-to-report checks.

The local pilot uses one stocked SKU and a small number of transactions. It covers synthetic financial documents and manual payment simulations. Banking, electronic tax submission and production scheduling are outside the pilot scope. The report opens locally with an empty cache until refreshed. GitHub Actions checks source files, tests and Compose definitions. Desktop refresh and recovery require the local stack.

## Release notes for owner review

[Sales and fulfillment screenshot](images/phase-8-fulfillment.jpg) · [Finance screenshot](images/phase-8-finance.jpg) · [Clean-clone validation](validation/phase-8.md)

The first portfolio release packages the Odoo setup, synthetic data and process simulator, purchase justification addon, JSON-2 extraction, PostgreSQL and dbt warehouse, and Power BI report. The reproduction guide and validation evidence accompany the release. Local credentials, database volumes and data caches stay on the workstation.

Review the evidence and confirm the publication destination and visibility before publishing. The GitHub repository is currently private.
