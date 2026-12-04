# Phase 8 release validation

[EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9) covers reproducibility, failure recovery and portfolio preparation. The owner authorized the work in [D-016](../../DECISIONS.md). Release sign-off is pending.

## Clean-clone and recovery results

The run started from GitHub `main` at `d1f4cf2` on December 3, 2026 in Bogotá. It used new Odoo, filestore and analytical PostgreSQL volumes, a separate Compose project and alternate loopback ports. The first warehouse build exposed a mismatch between the extraction URL and the dbt source key. The correction in `837769d` made dbt honor the same Odoo URL. The report also gained a **Warehouse Server** parameter for isolated refreshes.

| Check | Observed result |
| --- | --- |
| Odoo and synthetic workflows | Initialized the company and modules on fresh volumes, passed all seven purchase addon tests, imported the master data twice and replayed the business pilot twice. |
| JSON-2 recovery | Put two new synthetic partners in the extraction scope with the same `write_date`. Injected a failure inside the first page before checkpoint commit. The raw partner count and checkpoint were identical after failure. The retry landed both changes once. Repeating it applied zero changes. |
| Source comparison | The final comparison matched 264 records across all 16 configured Odoo models. |
| dbt | Built 25 models and passed all 90 data tests, including the pilot totals. |
| Power BI | The isolated project refreshed via the named server parameter. All 19 DAX checks passed against the new warehouse. The 19 checks also passed against the earlier workstation pilot with its audit history. |
| GitHub Actions | The first hosted run passed the eight API tests, reproducible fixture and report binding checks, and both Compose configuration checks. [GitHub Actions run](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/runs/47241317314) |

The fresh pilot received 10 units, shipped 3 and returned 1, leaving 6 in WH and 2 in NX2. It posted a vendor bill of USD 955.62 and net customer documents totaling USD 256.80 including USD 16.80 in tax. The workstation's preliminary PAB audit sale is absent in the fresh run. The same DAX validation supports both histories.

## Repeat the extraction recovery check

Follow the [clean-clone guide](../release.md#reproduce-the-pilot) through the initial full extraction. In the isolated Odoo shell, create two synthetic `res.partner` records in the Nexus Distribution company in one transaction. Confirm they share the same `write_date`. Allow the source cutoff to pass and record the current `res.partner` raw row count and checkpoint.

```powershell
uv run --project integration --locked python integration/extract.py incremental --model res.partner --page-size 1 --fail-page 1
uv run --project integration --locked python integration/extract.py incremental --model res.partner --page-size 1
uv run --project integration --locked python integration/extract.py incremental --model res.partner --page-size 1
uv run --project integration --locked python integration/extract.py verify
```

The first command should exit with code 1 and preserve the row count and checkpoint. The next two runs should report two changes and then zero. The final command should match the authorized source snapshot.

## Portfolio audit

Reviewed the README entry points, context authority and phase gates, release instructions, screenshots and source links. The repository credits the upstream AI Repository Context and Repository Documentation Readability conventions. Both screenshots show the clean synthetic replay. The release candidate remains on a private repository. See the [release package](../release.md).

The original clean replay is shown in the [fulfillment](../images/phase-8-fulfillment.jpg) and [finance](../images/phase-8-finance.jpg) screenshots.

## Dashboard revision on 2026-12-04

Converted the same model to TMDL with ten business tables, thirteen measures and fourteen relationships. Power BI Desktop opened and refreshed the revised project. All 19 pilot DAX checks matched. Selecting NX2 in the overview chart changed the stock card from eight to two. The fulfillment chart rendered a native date playback control. The historical pilot used to verify the revised layout had one visible movement date. The [overview screenshot](../images/power-bi-dashboard.jpg) shows that historical pilot.
