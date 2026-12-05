# Power BI report

Open [EnterpriseFlow.pbip](EnterpriseFlow.pbip) in Power BI Desktop to edit the report and semantic model. The project imports the synthetic portfolio history from local analytical PostgreSQL. PBIR stores a separate definition for each visual. TMDL stores the model as text, including one file per table with its measures and Power Query partitions.

[Report definition](EnterpriseFlow.Report/definition) · [Dashboard theme](EnterpriseFlow.Report/StaticResources/RegisteredResources/EnterpriseFlow.json)

## Portfolio report pages

These Power BI Desktop captures show the reconciled regional profiles from December 2024 through November 2026.

### Overview

Monthly closing stock, current inventory and receipts versus net deliveries by product category.

![Overview page with stock at each month-end, category comparisons and four operating metrics](../docs/images/portfolio-01-resumen.png)

### Purchases

Ordered and received units, receipt rate, category comparisons and supplier detail.

![Purchases page showing 30,574 units ordered, 28,936 received and a 94.64 percent receipt rate](../docs/images/portfolio-02-compras.png)

### Inventory

Current balances across six warehouses, with stock detail by warehouse and SKU.

![Inventory page showing 6,715 units in stock, six warehouse bars and the SKU balance table](../docs/images/portfolio-03-inventario.png)

### Sales & Deliveries

Shipments, returns and net deliveries, including a scatter point for each of the 24 months. **Product Movements** shows zero in **Returned** when a SKU has receipts or shipments and no returns in the filtered period.

![Sales and Deliveries page with monthly shipment and return points and two transaction tables](../docs/images/portfolio-04-ventas-entregas.png)

### Finance

Posted amounts in the selected currency, December 2024 opening activity, the remaining monthly trend and the document table ordered by posting date.

![Finance page showing rounded totals, a separate opening-month chart and monthly customer and supplier amounts](../docs/images/portfolio-05-finanzas.png)

## Edit and explore

- On **Overview**, use the monthly closing stock line to see how network inventory changed. On **Inventory**, compare current balances by warehouse and use the detail table for individual SKUs.
- Use the sidebar to switch between pages and filter the current page. In Desktop edit mode use **Ctrl + click** on a navigation button. Use **Clear filters** to reset the page slicers.
- Compare category totals in the horizontal charts on **Overview** and **Sales & Deliveries**. Use the SKU slicer and detail tables to inspect individual products.
- On **Sales & Deliveries**, each scatter point represents one month of shipments and returns. Hover over a point to see the month. The SKU and date filters apply to the points, and months without activity stay blank.
- The detail tables show individual records or groups. The KPI cards show the page-level totals.
- On **Finance**, the cards show amounts in millions to two decimal places. **Net customer billing** and **Net supplier billing** include tax and deduct posted credit notes. The opening month has its own scale, and the monthly trend starts in January 2025. The document table shows the exact signed amount for each invoice or credit note. Use **Document type** to find customer or supplier documents. The date, currency, partner and document type filters apply to the page.
- Edit the report through the Desktop authoring panes. Edit model measures there or under [TMDL tables](EnterpriseFlow.SemanticModel/definition/tables). Reopen the project after editing its versioned files externally.

## Connect and refresh

1. Start and populate the portfolio database with the `-WarehouseProfiles` option in the [24-month build instructions](../docs/release.md#build-the-24-month-history).
2. Open the project, select **Refresh**, and use database authentication for `127.0.0.1:55485`, database `enterpriseflow_landing`. Enter `enterpriseflow_analytics_reader` and the password in the local `infrastructure/secrets/dbt-reader-password.txt` file. On this workstation the database binds to loopback. Use a trusted TLS configuration for any networked environment. [PostgreSQL connector](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
3. Check **Overview**, **Purchases**, **Inventory**, **Sales & Deliveries**, and **Finance**. Run the [history validation query](validate-portfolio-history.dax) in DAX Query View and compare the results with the warehouse reconciliation.

For the pilot baseline, set **Warehouse Server** in Power Query's **Manage Parameters** to the pilot warehouse at `127.0.0.1:55432` or its chosen loopback port. Run [validate-pilot.dax](validate-pilot.dax) and set `IncludeAuditHistory` to `FALSE()` for a fresh ERP without the preliminary PAB sale.

## Portfolio validation and pilot reference

The [portfolio validation](../docs/validation/phase-8.md#regional-profiles-and-sidebar-layout) covers the current report, its five pages and the results for the full regional history.

The earlier pilot report refreshed against the synthetic pilot with audit history. All 19 DAX checks matched the expected pilot values.

| View | Observed result |
| --- | --- |
| Resumen | The stock card showed 8 units. Selecting the NX2 bar filtered the card to 2 units. Clearing the selection restored 8. |
| Finanzas | Selecting USD filtered the chart and document table. Net posted customer gross was USD 256.80 and net vendor gross was USD 955.62. |
| Ventas y entregas | The scatter chart rendered the Play control. The verified pilot had one visible movement date, so playback showed one frame. |

[Dashboard revision](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/commit/a88b1b26b1f00f468f2583ac718593005daae7ae) · [GitHub Actions validation](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/runs/47366323706)

## KPI definitions

| Area | Calculation and filter behavior |
| --- | --- |
| Procurement | Ordered and received quantities on confirmed purchase lines. Receipt rate divides received by ordered for the same lines and is blank with a zero denominator. The date filter uses the purchase order date. |
| Inventory | The inventory page shows units on hand at the latest warehouse build by product and warehouse. The overview trend reconstructs network closing stock from cumulative completed movements into and out of internal locations. Internal transfers cancel at network level. |
| Sales and fulfillment | Confirmed sales quantities use the order date. Completed movements use the physical movement date. Net delivered units equal internal-to-customer units minus customer-to-internal returns. Supplier receipts use supplier-to-internal movements. |
| Finance | Net posted customer and vendor amounts include signed credits. Use the posting date and document currency. Totals across currencies are blank. Customer gross includes tax. Measures represent posted invoices and credits, with cash collections outside their scope. |

Quantity measures aggregate only a single unit of measure. Product transfers within the warehouse network are already reflected in its balances. The finance page filters at document grain by posting date, currency or partner. Its currency list comes from posted documents, and the partner dimension contains counterparties referenced by the modeled facts.

See the [Phase 7 evidence](../docs/validation/phase-7.md) for the observed refresh and reconciliation results.
