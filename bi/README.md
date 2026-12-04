# Power BI report

Open [EnterpriseFlow.pbip](EnterpriseFlow.pbip) in Power BI Desktop to edit the report and semantic model. The project imports synthetic pilot data from local analytical PostgreSQL. PBIR stores a separate definition for each visual. TMDL stores the model as text, including one file per table with its measures and Power Query partitions.

[Dashboard preview](../docs/images/power-bi-dashboard.jpg) · [Report definition](EnterpriseFlow.Report/definition) · [Dashboard theme](EnterpriseFlow.Report/StaticResources/RegisteredResources/EnterpriseFlow.json)

## Edit and explore

- On **Resumen**, compare the warehouse balance with physical receipts, shipments and returns. Select a warehouse bar to filter the stock card.
- Use the sidebar to switch between pages. In Desktop edit mode use **Ctrl + click** on a button. Use **Limpiar filtros** to reset the page slicers.
- On **Ventas y entregas**, use Play to step through movement dates in the scatter chart. The movement history in the pilot is short, so playback shows only dates represented in the chart.
- Edit the report through the Desktop authoring panes. Edit model measures there or under [TMDL tables](EnterpriseFlow.SemanticModel/definition/tables). Reopen the project after editing its versioned files externally.

## Connect and refresh

1. Start and populate the database as described in the [warehouse runbook](../warehouse/README.md).
2. Open the project, select **Refresh**, and use database authentication for `127.0.0.1:55432`, database `enterpriseflow_landing`. Enter `enterpriseflow_analytics_reader` and the password in the local `infrastructure/secrets/dbt-reader-password.txt` file. On this workstation the database binds to loopback. Use a trusted TLS configuration for any networked environment. [PostgreSQL connector](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
3. Check **Resumen**, **Compras**, **Inventario**, **Ventas y entregas**, and **Finanzas**. Run [validate-pilot.dax](validate-pilot.dax) in DAX Query View after refresh. Every Actual value should equal Expected, including blanks.

For an isolated run, set **Warehouse Server** in Power Query's **Manage Parameters** to the alternate loopback host and port. In the DAX query, set `IncludeAuditHistory` to `FALSE()` for a fresh ERP where the preliminary PAB sale was never created.

## Verify the redesigned dashboard

The redesigned project refreshed in Power BI Desktop against the synthetic pilot with audit history. All 19 DAX checks matched the expected values.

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
| Inventory | Units on hand at the latest warehouse build, by product and warehouse. A date filter does not reconstruct historical balances. |
| Sales and fulfillment | Confirmed sales quantities use the order date. Completed movements use the physical movement date. Net delivered units equal internal-to-customer units minus customer-to-internal returns. Supplier receipts use supplier-to-internal movements. |
| Finance | Net posted customer and vendor amounts include signed credits. Use the posting date and document currency. Totals across currencies are blank. Customer gross includes tax. Measures represent posted invoices and credits, with cash collections outside their scope. |

Quantity measures aggregate only a single unit of measure. Product transfers within the warehouse network are already reflected in its balances. The finance page filters at document grain by posting date, currency or partner. Its currency list comes from posted documents, and the partner dimension contains counterparties referenced by the modeled facts.

See the [Phase 7 evidence](../docs/validation/phase-7.md) for the observed refresh and reconciliation results.
