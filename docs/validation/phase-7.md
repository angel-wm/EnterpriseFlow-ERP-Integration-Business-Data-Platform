# Phase 7 Power BI validation

[EFLOW-8](https://angel231995.atlassian.net/browse/EFLOW-8) covers the semantic model, report and reconciliation of the synthetic Odoo pilot. The owner accepted Phase 7 and authorized Phase 8 on 2026-12-03. See [D-016](../../DECISIONS.md).

## Reproduce the checks

1. Refresh the editable Power BI project using the read-only PostgreSQL role. Follow the [Power BI runbook](../../bi/README.md).
2. Run [validate-pilot.dax](../../bi/validate-pilot.dax) against the Desktop semantic model. Compare the actual and expected columns, including blank values.
3. Use the Inventory slicer to switch between WH and NX2. Use the Finance slicer to switch between USD and PAB and check the corresponding detail rows.

## Observed results on 2026-12-03

| Check | Result |
| --- | --- |
| Power BI Desktop | The existing Windows app version 2.160.1151.0 opened the PBIP, rendered all four report pages and refreshed the model from `analytics` in local PostgreSQL. Reopening the project and refreshing the final definition also passed. |
| Modeling MCP | The existing user-global MCP discovered the Desktop engine, connected to the local semantic model and executed DAX. The report defines ten imported business tables and thirteen measures. |
| Procurement | 10 units ordered and 10 recorded as received on confirmed lines. Receipt rate was 100%. Completed physical receipts also totaled 10 units. |
| Inventory | 8 units overall. Report slicers returned 6 for WH and 2 for NX2. The current balance remained 8 when the DAX query applied an unrelated calendar date. |
| Sales and fulfillment | 6 confirmed ordered units, 6 shipped, 4 returned and 2 net delivered. Cancelled order lines were excluded from confirmed sales. |
| Finance | USD 240.00 before tax, USD 16.80 tax and USD 256.80 net posted customer gross. Net vendor gross was USD 955.62. The PAB invoice and its credits netted to zero. The Currency slicer filtered both the totals and document details. The combined-currency total and an unrelated posting date returned blanks. |
| Versioned files | 36 Power BI project and report definition files passed validation against eight Microsoft JSON Schema versions. The report has no data cache in Git. |

All 19 DAX checks matched the expected SQL and pilot values in the final Desktop model. The repository contains the editable report and model. The pilot runs in Power BI Desktop against the local source.
