# Phase 4 purchase justification

The owner accepted the addon and verification on 2026-12-03 and authorized Phase 5. See [EFLOW-5](https://angel231995.atlassian.net/browse/EFLOW-5) and [D-013](../../DECISIONS.md).

## Business control and native behavior

Nexus Distribution's pilot uses an internal purchase justification so a reviewer can see why a purchase was made, including orders below the native approval threshold. This is the selected control for the fictional company. In the unmodified local Odoo instance, a synthetic order with empty terms and no dedicated justification reached the purchase state under one-step approval. The test transaction was rolled back.

Odoo's native approval compares the order amount against the company's threshold or checks the purchase manager role. The native purchase note is optional. The [purchase justification addon](../../odoo/addons/enterpriseflow_purchase_control/__manifest__.py) adds a dedicated, tracked text field and a company setting. The control starts disabled for each company. For an enabled company, the confirmation action and ORM reject blank or whitespace-only values before an order enters approval or the purchase state. Standard buyer and manager permissions still apply. [Native purchase logic](https://github.com/odoo/odoo/blob/19.0/addons/purchase/models/purchase_order.py#L567) · [Odoo ORM constraints](https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html#odoo.api.constrains)

## Install and enable

From the repository root, stop the Odoo web service, install the addon in the existing database, and restart the service. Keep PostgreSQL running. Use `--update=enterpriseflow_purchase_control` in place of `--init=enterpriseflow_purchase_control` for a module update.

```powershell
$compose = 'infrastructure/compose.yaml'
docker compose -f $compose stop odoo
docker compose -f $compose run --rm -T odoo odoo --database=enterpriseflow --init=enterpriseflow_purchase_control --without-demo=True --no-http --stop-after-init
docker compose -f $compose up -d --wait odoo
```

As an administrator, open Nexus Distribution under **Settings → Users & Companies → Companies** and enable **Require purchase justification**. A buyer can enter the reason on the request for quotation before sending it for approval. Previously confirmed orders retain their history. Return any pending undocumented RFQ to draft before resubmitting it. If a draft is copied, the buyer supplies a fresh reason.

## Verification procedure

On a separate Compose project with Purchase and the pilot modules installed, append `--test-tags=/enterpriseflow_purchase_control` to the install and update commands. The suite checks the inherited form, a documented confirmation, blank and whitespace rejection, ORM create/write enforcement, native purchase access, native two-step approval and the behavior of existing orders when enabling the policy.

To check the full workflow in that disposable database, import the Phase 2 master data, enable the company policy, then run [the business pilot](phase-3.md#run-and-reconcile). Purchases, receipts, transfers, sales and the financial totals must still reconcile.

## Observed results on 2026-12-03

| Check | Result |
| --- | --- |
| Clean installation and module update | Seven tests passed on install and seven passed on update in an isolated Compose project. |
| Permissions and approval | The synthetic buyer could confirm a documented order. Blank or whitespace-only reasons, forbidden direct writes, unauthorized editing and buyer changes to the company policy were rejected. The native manager approval still applied above the two-step threshold. |
| End-to-end regression | The enabled control preserved 8 ending units, 2 net delivered units, a vendor bill of USD 955.62 and net customer documents of USD 256.80 including tax. The isolated project was removed after verification. |
| Local deployment | Backed up the pilot database and filestore, installed the addon and enabled it for Nexus Distribution. The web interface showed an editable justification on an unsaved RFQ. A rolled-back live check rejected an undocumented purchase and accepted one with a reason. Odoo restarted healthy and the existing pilot reconciled to the same quantities and amounts. |
