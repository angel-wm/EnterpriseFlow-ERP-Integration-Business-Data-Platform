# Phase 8 release validation

[EFLOW-9](https://angel231995.atlassian.net/browse/EFLOW-9) covers reproducibility, failure recovery and portfolio preparation. The owner authorized the work in [D-016](../../DECISIONS.md) and approved the complete private release on 2026-12-05.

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

## Portfolio master-data fixture on 2026-12-04

[EFLOW-67](https://angel231995.atlassian.net/browse/EFLOW-67) starts with the standalone [portfolio generator](../../simulation/generate_portfolio_master_data.py). Run it from the repository root to write the JSON fixture to standard output.

```powershell
uv run --project simulation --locked python simulation/generate_portfolio_master_data.py --seed 20261204
```

The local check used the existing simulation environment. Seed `20261204` reproduced the same fixture with 6 warehouses, 600 customers, 60 suppliers, 25 categories, 1,500 products and 1,837 supplier offers. Seed `20261205` changed commercial attributes and preserved the master keys. Checks covered unique keys, warehouse and category references, supplier specialization and offer prices below list prices.

### Odoo catalog import

Loaded the full catalog in the separate `enterpriseflow-portfolio` Compose project at loopback port `18079`. The first load took 165.76 seconds and created 4,027 managed records. It reused the default central warehouse. Repeating the same seed took 32.24 seconds and found 4,027 unchanged records, with zero creates or updates and the same record-ID fingerprint. A verification-only pass took 32.48 seconds and returned the same counts and fingerprint. The wrapper rejected the pilot Compose project before starting the import.

The existing pilot also passed read-only verification for all eight managed records. Partner rank checks use the seeded values as minimums so transactions can increase the ranks without invalidating the master data.

These timings cover catalog generation and ORM import. See the representative-month results below for operations, extraction and dbt.

## Representative portfolio month on 2026-12-04

Ran [EFLOW-66](https://angel231995.atlassian.net/browse/EFLOW-66) for November 2026 with seed `20261204`. Four replenishment cycles supplied one central and five regional warehouses. The month engaged 18 repeat customers, 54 suppliers and 136 of the 1,500 products. Odoo posted 112 vendor bills, 72 customer invoices and six linked credit notes, with activity on 20 movement dates. Replaying the same plan reconciled the recorded month without creating more transactions.

| Check | Result |
| --- | --- |
| Odoo operations and reconciliation | 121.58 s to generate and reconcile. 3.33 s to verify the replay. |
| JSON-2 extraction and independent source verification | 7.54 s for the corrected full extraction and 5.94 s for verification. Matched 5,895 records across 16 models. |
| dbt | 28.72 s. Built 25 models and passed 90 checks. The original pilot-specific assertion runs only with `validate_pilot` enabled. |
| Power BI Desktop | About 9.25 s from the second refresh click to the latest partition refresh timestamp. All 12 DAX checks matched after refresh. |
| Inventory and fulfillment | 920 units received, 650 net units delivered, 270 on hand. WH held 145 units and each regional warehouse held 25. |
| Posted USD documents | Net customer gross USD 495,808.15 and vendor gross USD 536,818.44. Both matched the Odoo reconciliation. |

The first warehouse build flagged customer references because the earlier extractor omitted 18 customers at a page boundary. JSON-2 serializes `write_date` to whole seconds even when the database orders by fractions of a second. The corrected extractor reads boundary seconds in ID order, and verification uses an independent ID-ordered source scan. The full replay recovered all 18 rows and both failed relationship checks passed on rebuild. An incremental replay of the unchanged month applied zero changes across all 16 models.

The Power BI benchmark used a copy of the report connected to `127.0.0.1:55484`. The second refresh reused the established database connection. The [portfolio DAX query](../../bi/validate-portfolio-month.dax) matched the catalog, stock, movements and posted amounts. The dashboard overview showed all six warehouses. The sales playback showed multiple dates, but its scatter plot was empty because none of the 150 date-SKU pairs had both a shipment and a return. [EFLOW-68](https://angel231995.atlassian.net/browse/EFLOW-68) tracks visual review and the expanded history before the five final captures.

## Category charts and movement playback on 2026-12-04

Refreshed a copy of the revised report against the isolated November warehouse. **Resumen** showed horizontal bars for receipts and net deliveries by category. **Ventas y entregas** showed shipments and returns by category, with the SKU filter and transaction detail tables available on the page.

Playback plotted shipment-only points on November 27 and displayed a separate point for returns on November 12. The axes use zero on the missing side of an active date-SKU pair. An inactive pair stays blank. All 16 DAX checks matched, including 144 shipment-only points, six return-only points and zero inactive points.

The owner confirmed 24 months for the release in [D-018](../../DECISIONS.md#portfolio-scope--2026-12-04). This visual check used the representative month. See the [regional history and dashboard acceptance](#dashboard-acceptance-on-2026-12-05) for the final review.

## Interim history refresh on 2026-12-04

An extraction made during an Odoo month commit left some sales lines without their order headers. The warehouse build caught the missing relationships and did not build `analytics.dim_date`, so Power BI blocked refresh at **Calendar**. A stable source cut through March 2026 verified 38,160 records by ID. The warehouse rebuilt and matched all 16 months against Odoo. Power BI then refreshed on `127.0.0.1:55485`. It showed 17,152 ordered purchase units, 16,267 received units, a 94.84% receipt rate and 4,835 ending units. Generation of the remaining months continued after the source check released the lock.

## Full portfolio history

Generated December 2024 through November 2026 with seed `20261204`. Odoo verified the physical closing stock by SKU and warehouse and posted amounts before committing each month. The warehouse rebuilt after the final commit. Independent JSON-2 verification matched 54,677 authorized records, and the warehouse matched Odoo for all 24 months. dbt built 25 models and passed all 90 checks.

| Measure | Observed result |
| --- | ---: |
| Purchase orders | 2,748 |
| Purchase units ordered and received | 25,347 ordered, 24,070 received (94.96%) |
| Sales orders | 1,920 |
| Sales units ordered and shipped | 18,323 ordered, 17,048 shipped (93.04%) |
| Returns and net deliveries | 144 returned, 16,904 net delivered |
| Internal transfers | 480 |
| Ending inventory | 7,166 units across six warehouses |
| USD net posted customer gross | 12,078,575.86 |
| USD posted vendor gross | 12,742,478.43 |

The simulator kept the original order quantities on partial receipts and dispatches and closed the unfulfilled balances on those pickings. Vendor bills and customer invoices used actual quantities. Customer returns were linked to their original deliveries and credit notes.

Power BI Desktop refreshed against this baseline warehouse. All 18 DAX values matched the reconciled results, including 1,195 products with movement and 333 customers and 60 suppliers with orders. The review covered **Resumen**, **Compras**, **Inventario**, **Ventas y entregas** and **Finanzas**. The [current gallery](../../bi/README.md#portfolio-report-pages) uses the later regional history.

## Portfolio design verification

The design pass aligned the report content to an 8 px grid, standardized series colors and Spanish field captions, and widened the detail tables. All 11 tested foreground and background color pairs passed the design framework's WCAG AA contrast check. Power BI Report Authoring CLI 0.5.0 reported zero errors and two warnings for schema URLs it could not fetch. The CLI captured all five rendered pages from Power BI Desktop.

In a fresh Desktop session, the editable project opened before the imported data was available. With the portfolio warehouse running, **Home → Refresh** loaded Calendar and the other tables. All 18 [history validation values](../../bi/validate-portfolio-history.dax) matched again after refresh.

The stock charts show whole units. The modeled closing balance is 3,854 units at the central warehouse and 660 to 664 at each regional warehouse, with 399 to 424 distinct SKUs in stock per region. The demand-based fixture replenishes each requested SKU with one extra unit, and regional warehouses receive similar weekly order volumes. The close regional balances reflect that fixture policy.

Sales and Finance now use a 1,440 × 1,120 canvas with fit-to-width viewing. Full-page captures showed 12 complete detail rows in each Sales table and 14 in the posted documents table. Four cards show amounts for the selected currency. The original USD amounts matched the live DAX query and the cards remove the separate totals table's internal scrollbar. The document detail table retains scrolling for the 4,812 documents in the loaded history.

## Warehouse profile experiment

A separate simulation replayed the baseline and tested differentiated regional assortments, reserve levels and replenishment schedules over the same 24 months. The baseline replay matched the six reconciled closing balances. The candidate used the same master-data generator and checked weekly inventory conservation at SKU level and stock availability before every dispatch and transfer.

| Warehouse | Baseline closing units | Candidate closing units | Candidate orders |
| --- | ---: | ---: | ---: |
| Central | 3,854 | 3,899 | 400 |
| Colon | 663 | 965 | 516 |
| Arraijan | 662 | 504 | 410 |
| Penonome | 660 | 186 | 221 |
| Santiago | 664 | 389 | 316 |
| David | 663 | 573 | 414 |

Regional market sizes and product specialties are synthetic scenario assumptions. Scheduled replenishments cover committed orders through the next review and allow extra transfers when same-week demand exceeds stock. Penonome needed seven off-schedule weeks, and Santiago and David needed five each. Across two additional seeds, the regional ranges were 188–963 and 185–981 units. The experiment ran outside Odoo and PostgreSQL. The release dataset continues to use the reconciled baseline.

## Regional profiles and sidebar layout

The reproducible `-WarehouseProfiles` option plans staggered replenishments, transfers from existing inventory, seasonal shipped quantities and variable customer returns. Odoo committed and reconciled all 24 months from December 2024 through November 2026. JSON-2 verification completed on the stable history, dbt built 25 models and passed 90 checks, and the warehouse matched Odoo for all 24 months.

The new history includes 2,361 sales orders, 2,700 purchase orders, 332 transfers, 22,469 shipped units and 248 returned units. The six warehouses closed with 6,715 units. Central held 3,950, Colon 996, David 618, Arraijan 539, Santiago 418 and Penonome 194.

| Monthly measure | Range |
| --- | ---: |
| Shipped units | 708–1,367 |
| Returned units | 3–20 |

The layout uses a 1,440 × 960 canvas across five pages. The sidebar groups navigation above a separate filter section and includes the page reset button. The sales scatter uses one point per month across the filtered interval. In the prior dataset, every month had six returns, so aggregating that dataset alone still produced a horizontal line.

The live Power BI model matched all 18 history values and all six warehouse balances. The scatter query returned 24 distinct shipment and return pairs. The Power BI project uses the reconciled regional landing database on the workstation's usual port, 55485. The earlier database volume remains available separately.

The live Power BI trend query matched the 24 network stock closings and 48 monthly financial amounts against the warehouse reconciliation. The refreshed captures show a continuous month axis, a separate scale for December 2024 opening activity, and Finance cards rounded to two decimals in millions. The underlying financial measures and document amounts retain their original precision.

## Dashboard acceptance on 2026-12-05

The owner accepted the five-page dashboard. Power BI Report Authoring CLI captured all five pages from the editable project loaded with the reconciled regional history. Each PNG was reviewed at full canvas and embedded in the [report gallery](../../bi/README.md#portfolio-report-pages). The capture shows 6,715 units in ending stock, 22,469 shipped units and 248 returned units. The open report returned the same values through DAX.

[EFLOW-68](https://angel231995.atlassian.net/browse/EFLOW-68) records dashboard acceptance. [EFLOW-29](https://angel231995.atlassian.net/browse/EFLOW-29) tracks release publication and the broader Phase 8 closeout.

The document-detail follow-up verified 2,361 customer invoices, 248 customer credits and 2,700 supplier invoices. The table now shows one signed amount per document, latest posting date first. The existing customer and supplier cards still provide separate totals. The purchase and inventory table captures show the centered numeric columns.

The final report uses English labels across all five pages. The detail tables hide grand totals, and both Sales & Deliveries tables omit the unit-of-measure column. The live model returned 248 units in both the original returns measure and the product detail measure. The detail measure displayed zero for 1,287 SKUs with activity and no returns across the full period. On November 28, 2026, all 1,499 SKUs without activity had a blank result in that measure.

After refreshing the report, Power BI returned 645 distinct customer and supplier display names, with zero containing the word `Synthetic`. The dataset is synthetic. The portfolio generator omits the prefix on new fixtures. The report also removes it during import for fixtures already loaded into the warehouse.

## Final owner approval on 2026-12-05

The owner approved the complete Phase 8 release, including the reproduction guide, documented scope and validation evidence. The approved private snapshot is [`430bb1f`](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/commit/430bb1feddf4b7b152fa62bd474f2db473cf9ce2), with the editable Power BI project, five current captures, and English and Spanish readmes. [GitHub Actions](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/runs/47583822702) passed for that snapshot. [EFLOW-54](https://angel231995.atlassian.net/browse/EFLOW-54) records the approval.
