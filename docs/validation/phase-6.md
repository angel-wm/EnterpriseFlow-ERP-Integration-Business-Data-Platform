# Phase 6 analytical warehouse validation

[EFLOW-7](https://angel231995.atlassian.net/browse/EFLOW-7) covers the dbt warehouse and reconciliation of the synthetic Odoo pilot. The owner accepted Phase 6 and authorized Phase 7 on 2026-12-03. See [D-015](../../DECISIONS.md).

## Models and grain

| Model group | One row per |
| --- | --- |
| Dimensions | Product variant, partner, currency, warehouse, stock location or calendar date. |
| Purchase and sales facts | Odoo order line. |
| Stock movements | Completed Odoo stock move. |
| Financial facts | Posted customer or vendor invoice or credit note, or a line of one of those documents. |
| Inventory balance | Product variant and warehouse. |

Stock balances sum movements into and out of each warehouse's stock root and its descendants. A transfer adds units to the receiving warehouse and subtracts them from the sending warehouse. Order and movement dates use `America/Panama` where timestamps require conversion. Finance uses the posting date and keeps document amounts in their source currency. Credit notes carry the opposite sign of invoices.

## Observed results on 2026-12-03

| Check | Result |
| --- | --- |
| Runtime | `dbt debug` passed with dbt Core 1.12.8, dbt-postgres 1.11.0, Python 3.12.16 and analytical PostgreSQL 18.7. |
| Build and quality | Two builds completed with 25 models and 90 data tests. Each reported 115 passes, zero warnings, errors or skips. The 12 mart fingerprints matched across builds. |
| Inventory | 10 units received, 2 net delivered and 8 ending units. WH held 6 and NX2 held 2. |
| USD financial totals | Vendor bill of USD 955.62. Net customer documents totaled USD 256.80, including USD 240.00 untaxed and USD 16.80 in tax. |
| Currency | The PAB audit invoice and credit note netted to zero in PAB. Reconciliation retained separate totals by currency. |
| Database roles | The reporting role read `analytics` and was denied raw and intermediate access and writes. The builder read the raw projection and was denied writes to it. |
| dbt MCP | After reopening the project, Codex Desktop discovered all three tools exposed by the project-local server. A separate MCP client also verified the launcher. The launcher uses dbt MCP 2.10.3 and the reader profile. |

## Codex Desktop verification

| Tool | Observed result |
| --- | --- |
| `list` | Found the `enterpriseflow.pilot_totals` test. |
| `get_node_details_dev` | Returned `model.enterpriseflow.fct_stock_movement` as a table in the `analytics` schema. |
| `get_lineage_dev` | Returned `stg_odoo_stock_moves` as a direct input and `mart_inventory_balance` as a direct downstream model. |

The standard build checks source grain, relationships, required fields and financial reconciliation. The `validate_pilot` variable enables additional assertions for the pilot totals above. See the [warehouse runbook](../../warehouse/README.md) for the commands.
