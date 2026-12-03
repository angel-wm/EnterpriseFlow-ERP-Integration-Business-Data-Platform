# Phase 3 business-process validation

The owner accepted Phase 3 on 2026-12-03 and authorized Phase 4. See [EFLOW-4](https://angel231995.atlassian.net/browse/EFLOW-4) and [D-012](../../DECISIONS.md).

The Nexus Distribution pilot uses the synthetic [Phase 2 master data](phase-2.md), one stocked switch and the two pilot warehouses. The [transaction fixture](../../simulation/business-pilot.json) fixes quantities and selling price. Purchase cost comes from the existing pilot supplier offer.

## Run and reconcile

Run from the repository root with the [local ERP](../../infrastructure/README.md) healthy. The PowerShell runner calls Odoo business actions and wizards through the Odoo shell. It targets the synthetic Nexus Distribution company and writes through the ORM.

```powershell
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage rfq
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage purchase
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage transfer
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage quote
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage sales
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage variants
pwsh -NoProfile -File simulation/run-business-pilot.ps1 -Stage reconcile
```

Confirm the draft RFQ and quotation in the web interface if reviewing one stage at a time. The purchase and sales stages also confirm a draft through Odoo when run unattended. Use `-Stage all` for the unattended run on the same Phase 2 baseline. Existing pilot documents are reused. The variants run inside savepoints and roll back their changes.

## Observed business results

| Workflow | Odoo evidence in the local pilot | Result |
| --- | --- | --- |
| Purchase and receipts | `P00001`, `WH/IN/00001`, `WH/IN/00002`, `BILL/2026/12/0001` | Confirmed the order in the web interface. Received 6 units, accepted the backorder and received the remaining 4. Posted the linked USD vendor bill. |
| Internal transfer | `WH/INT/00001` | Moved 4 units from WH to NX2. Stock was 6 at WH and 4 at NX2 after the transfer. |
| CRM and sale | `EFLOW-4 Pilot opportunity`, `S00003`, `NX2/OUT/00003`, `NX2/OUT/00004`, `INV/2026/00002` | Confirmed the linked USD quotation in the web interface, delivered 2 units then 1 on a backorder, and posted the invoice. |
| Return and cancellation | `NX2/IN/00004`, `RINV/2026/00003`, `S00004` | Returned one unit against the original delivery, posted its linked credit note and canceled a separate quotation with no picking. |
| Vendor return | Standard return wizard in a temporary scenario | A one-unit return lowered WH from 6 to 5. The transaction rolled back. |
| Replenishment | Manual buy rule on NX2 in a temporary scenario | At 2 units on hand, a minimum of 3 and target of 5 generated a draft RFQ for 3 units. The transaction rolled back. |
| Payment registration | Manual payment wizard in separate temporary scenarios | Odoo marked the vendor payment of USD 955.62 and the customer payment of USD 256.80 as paid. The transactions rolled back, leaving the source document balances intact. |

The first sales check exposed the inherited PAB price list. In the local audit trail, the preliminary order `S00001` is fully offset by returns and linked credit notes. The corrected USD order uses an explicit pilot price list. The reconciliation below uses the USD order.

| Reconciliation | Observed |
| --- | --- |
| Received, net delivered and end stock | 10 received. 3 shipped minus 1 returned gives 2 net delivered. 6 at WH plus 2 at NX2 gives 8 ending units. |
| Vendor bill | USD 893.10 before tax, USD 62.52 tax and USD 955.62 total. |
| Customer invoice less credit | USD 240.00 before tax, USD 16.80 tax and USD 256.80 total. Both posted journal entries balance to the cent. |

## Reproducibility

On 2026-12-03 the unattended run was repeated in a temporary Compose project with fresh database and filestore volumes. The verification configured the company, installed the pilot modules, regenerated and imported the Phase 2 master data, and ran every Phase 3 stage. Receipt and delivery splits, the return quantity, ending warehouse balances, USD amounts, replenishment and both manual-payment results matched the local pilot. The temporary project and its volumes were removed after verification.

The scope covers local synthetic invoicing, returns and manual payment registration. It excludes transfers of funds, bank sync, tax submission and volume expansion. See Odoo's [stock validation](https://github.com/odoo/odoo/blob/19.0/addons/stock/models/stock_picking.py), [purchase billing](https://github.com/odoo/odoo/blob/19.0/addons/purchase/models/purchase_order.py) and [payment wizard](https://github.com/odoo/odoo/blob/19.0/addons/account/wizard/account_payment_register.py) for the workflow sources.
