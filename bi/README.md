# Power BI report

Open [EnterpriseFlow.pbip](EnterpriseFlow.pbip) in Power BI Desktop. The report imports synthetic pilot data from the local analytical PostgreSQL database. The editable report and semantic model are versioned as PBIR and a tabular model definition.

## Connect and refresh

1. Start and populate the database as described in the [warehouse runbook](../warehouse/README.md).
2. Open the project, select **Refresh**, and use database authentication for `127.0.0.1:55432`, database `enterpriseflow_landing`. Enter `enterpriseflow_analytics_reader` and the password in the local `infrastructure/secrets/dbt-reader-password.txt` file. On this workstation the database binds to loopback. Use a trusted TLS configuration for any networked environment. [PostgreSQL connector](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
3. Check Procurement, Inventory, Sales and Fulfillment, and Finance. Run [validate-pilot.dax](validate-pilot.dax) in DAX Query View after refresh. Every Actual value should equal Expected, including blanks.

For an isolated run, set **Warehouse Server** in Power Query's **Manage Parameters** to the alternate loopback host and port. In the DAX query, set `IncludeAuditHistory` to `FALSE()` for a fresh ERP where the preliminary PAB sale was never created.

## KPI definitions

| Area | Calculation and filter behavior |
| --- | --- |
| Procurement | Ordered and received quantities on confirmed purchase lines. Receipt rate divides received by ordered for the same lines and is blank with a zero denominator. The date filter uses the purchase order date. |
| Inventory | Units on hand at the latest warehouse build, by product and warehouse. A date filter does not reconstruct historical balances. |
| Sales and fulfillment | Confirmed sales quantities use the order date. Completed movements use the physical movement date. Net delivered units equal internal-to-customer units minus customer-to-internal returns. Supplier receipts use supplier-to-internal movements. |
| Finance | Net posted customer and vendor amounts include signed credits. Use the posting date and document currency. Totals across currencies are blank. Customer gross includes tax. Measures represent posted invoices and credits, with cash collections outside their scope. |

Quantity measures aggregate only a single unit of measure. Product transfers within the warehouse network are already reflected in its balances. The finance page filters at document grain by posting date, currency or partner. Its currency list comes from posted documents, and the partner dimension contains counterparties referenced by the modeled facts.

See the [Phase 7 evidence](../docs/validation/phase-7.md) for the observed refresh and reconciliation results.
