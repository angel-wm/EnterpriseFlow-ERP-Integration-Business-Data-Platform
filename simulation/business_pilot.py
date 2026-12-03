"""Run the approved synthetic pilot with Odoo's normal business actions."""

import base64
import json
from decimal import Decimal, ROUND_HALF_UP

from odoo import Command, fields


def require(condition, message):
    if not condition:
        raise ValueError(message)


def cents(amount):
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def document(record):
    return {"id": record.id, "name": record.name, "model": record._name}


class DiscardVariant(Exception):
    """Roll back a temporary exception scenario after recording its result."""


class Pilot:
    def __init__(self, env, fixture):
        self.fixture = fixture
        self.company = env.ref("base.main_company")
        require(
            env.cr.dbname == "enterpriseflow"
            and (self.company.name, self.company.country_id.code, self.company.currency_id.name)
            == ("Nexus Distribution", "PA", "USD"),
            "Target must be the local synthetic Nexus Distribution company.",
        )
        self.env = env(user=env.user, context={**env.context, "allowed_company_ids": self.company.ids,
                                               "tracking_disable": True, "mail_create_nosubscribe": True})
        self.product = self.master("product_switch").product_variant_id
        self.supplier = self.master("partner_supplier")
        self.customer = self.master("partner_customer")
        self.primary = self.env.ref("stock.warehouse0")
        self.secondary = self.master("warehouse_secondary")
        self.offer = self.master("offer_switch")

    def master(self, name):
        return self.env.ref(f"enterpriseflow_pilot.{name}")

    def saved(self, name):
        return self.env.ref(f"enterpriseflow_business.{name}", raise_if_not_found=False)

    def save(self, name, record):
        self.env["ir.model.data"].create({
            "module": "enterpriseflow_business", "name": name, "model": record._name, "res_id": record.id,
        })
        return record

    def quantity(self, location):
        return self.product.with_context(location=location.id).qty_available

    def stocks(self):
        return [self.quantity(warehouse.lot_stock_id) for warehouse in (self.primary, self.secondary)]

    def finish_picking(self, picking, quantity):
        picking.ensure_one()
        if picking.state == "draft":
            picking.action_confirm()
        picking.action_assign()
        move = picking.move_ids.filtered(lambda row: row.product_id == self.product and row.state != "cancel")
        move.ensure_one()
        move.quantity = quantity
        move.picked = True
        action = picking.button_validate()
        if isinstance(action, dict) and action.get("res_model") == "stock.backorder.confirmation":
            self.env["stock.backorder.confirmation"].with_context(action["context"]).create({
                "pick_ids": [Command.set(picking.ids)],
                "backorder_confirmation_line_ids": [
                    Command.create({"picking_id": picking.id, "to_backorder": True})
                ],
            }).process()
        require(picking.state == "done" and move.quantity == quantity, "Picking quantity or state differs.")

    def complete_batches(self, first, quantities):
        first.ensure_one()
        current = first
        documents = []
        for i, quantity in enumerate(quantities):
            self.finish_picking(current, quantity)
            documents.append(document(current) | {"quantity": quantity})
            if i < len(quantities) - 1:
                current = self.env["stock.picking"].search([("backorder_id", "=", current.id)])
                current.ensure_one()
        return documents

    def rfq(self):
        order = self.saved("purchase_order")
        if not order:
            require(self.stocks() == [0, 0], "Opening stock must be zero in both pilot warehouses.")
            values = {
                "partner_id": self.supplier.id, "partner_ref": "EFLOW-4-PILOT-PO",
                "company_id": self.company.id, "picking_type_id": self.primary.in_type_id.id,
                "order_line": [Command.create({
                    "product_id": self.product.id, "product_qty": sum(self.fixture["receipt_batches"]),
                    "product_uom_id": self.product.uom_id.id, "price_unit": self.offer.price,
                })],
            }
            if getattr(self.company, "enterpriseflow_require_purchase_justification", False):
                values["enterpriseflow_purchase_justification"] = self.fixture["purchase_justification"]
            order = self.save("purchase_order", self.env["purchase.order"].create(values))
        return document(order) | {"state": order.state}

    def purchase(self):
        self.rfq()
        order = self.saved("purchase_order")
        bill = self.saved("vendor_bill")
        receipts = []
        if not bill:
            if order.state in ("draft", "sent"):
                order.button_confirm()
            require(order.state in ("purchase", "done"), "The pilot purchase order was not confirmed.")
            receipts = self.complete_batches(order.picking_ids.filtered(lambda p: not p.backorder_id),
                                             self.fixture["receipt_batches"])
            order.action_create_invoice()
            bill = order.invoice_ids.filtered(lambda m: m.move_type == "in_invoice")
            bill.ensure_one()
            bill.write({"invoice_date": fields.Date.context_today(bill), "ref": "EFLOW-4-PILOT-BILL"})
            bill.action_post()
            self.save("vendor_bill", bill)
            require(self.stocks() == [10, 0], "Receipts must leave 10 units at the primary warehouse.")
        return {"order": document(order), "receipts": receipts, "bill": document(bill)}

    def transfer(self):
        transfer = self.saved("warehouse_transfer")
        if not transfer:
            require(self.saved("vendor_bill") and self.stocks() == [10, 0], "Finish the purchase stage first.")
            units = self.fixture["transfer_units"]
            source, destination = self.primary.lot_stock_id, self.secondary.lot_stock_id
            transfer = self.env["stock.picking"].create({
                "picking_type_id": self.primary.int_type_id.id, "company_id": self.company.id,
                "location_id": source.id, "location_dest_id": destination.id, "origin": "EFLOW-4-PILOT",
                "move_ids": [Command.create({
                    "product_id": self.product.id, "product_uom_qty": units, "product_uom": self.product.uom_id.id,
                    "location_id": source.id, "location_dest_id": destination.id,
                })],
            })
            self.finish_picking(transfer, units)
            self.save("warehouse_transfer", transfer)
            require(self.stocks() == [6, 4], "The transfer must leave 6 units at WH and 4 at NX2.")
        return {"picking": document(transfer), "stock": self.stocks()}

    def quote(self):
        order = self.saved("sale_order")
        if not order:
            require(self.saved("warehouse_transfer"), "Finish the transfer before creating the quotation.")
            lead = self.saved("opportunity")
            if not lead:
                lead = self.save("opportunity", self.env["crm.lead"].create({
                    "name": "EFLOW-4 Pilot opportunity", "type": "opportunity", "partner_id": self.customer.id,
                    "company_id": self.company.id,
                    "expected_revenue": sum(self.fixture["delivery_batches"]) * self.fixture["sale_unit_price_cents"] / 100,
                }))
            order = self.save("sale_order", self.env["sale.order"].create({
                "partner_id": self.customer.id, "warehouse_id": self.secondary.id,
                "company_id": self.company.id, "opportunity_id": lead.id, "client_order_ref": "EFLOW-4-PILOT-SO",
                "pricelist_id": self.usd_pricelist().id,
                "order_line": [Command.create({
                    "product_id": self.product.id, "product_uom_qty": sum(self.fixture["delivery_batches"]),
                    "product_uom_id": self.product.uom_id.id,
                    "price_unit": self.fixture["sale_unit_price_cents"] / 100,
                })],
            }))
        return document(order) | {"state": order.state}

    def usd_pricelist(self):
        pricelist = self.saved("usd_pricelist")
        if not pricelist:
            pricelist = self.save("usd_pricelist", self.env["product.pricelist"].create({
                "name": "Nexus Pilot USD", "currency_id": self.company.currency_id.id, "company_id": self.company.id,
            }))
        require(pricelist.currency_id == self.company.currency_id, "The pilot pricelist must remain in USD.")
        return pricelist

    def return_units(self, picking, units):
        wizard = self.env["stock.return.picking"].with_context(
            active_model="stock.picking", active_id=picking.id, active_ids=picking.ids
        ).create({"picking_id": picking.id})
        wizard.product_return_moves.filtered(lambda line: line.product_id == self.product).quantity = units
        action = wizard.action_create_returns()
        result = self.env["stock.picking"].browse(action["res_id"])
        self.finish_picking(result, units)
        require(result.move_ids.origin_returned_move_id in picking.move_ids, "Missing link to original stock move.")
        return result

    def sales(self):
        self.quote()
        order = self.saved("sale_order")
        credit = self.saved("credit_note")
        deliveries = []
        if not credit:
            if order.state in ("draft", "sent"):
                order.action_confirm()
            require(order.state == "sale", "The pilot sale order was not confirmed.")
            deliveries = self.complete_batches(order.picking_ids.filtered(lambda p: not p.backorder_id),
                                               self.fixture["delivery_batches"])
            wizard = self.env["sale.advance.payment.inv"].with_context(
                active_model="sale.order", active_id=order.id, active_ids=order.ids
            ).create({"advance_payment_method": "delivered", "sale_order_ids": [Command.set(order.ids)]})
            wizard.create_invoices()
            invoice = order.invoice_ids.filtered(lambda m: m.move_type == "out_invoice")
            invoice.ensure_one()
            invoice.action_post()
            self.save("customer_invoice", invoice)

            quantity = self.fixture["customer_return_units"]
            first_delivery = self.env["stock.picking"].browse(deliveries[0]["id"])
            self.save("customer_return", self.return_units(first_delivery, quantity))
            credit = self.refund(invoice, quantity, "EFLOW-4 synthetic delivery return")
            self.save("credit_note", credit)
            canceled = order.copy({"client_order_ref": "EFLOW-4-CANCEL-QUOTE"})
            canceled.action_cancel()
            self.save("canceled_quote", canceled)
        return {"order": document(order), "deliveries": deliveries, "credit": document(credit)}

    def refund(self, invoice, quantity, reason):
        reversal = self.env["account.move.reversal"].with_context(
            active_model="account.move", active_ids=invoice.ids
        ).create({"journal_id": invoice.journal_id.id, "reason": reason})
        reversal.refund_moves()
        credit = reversal.new_move_ids
        credit.ensure_one()
        credit.invoice_line_ids.filtered(lambda row: row.product_id == self.product).quantity = quantity
        credit.action_post()
        return credit

    def variants(self):
        baseline = self.stocks()
        bill = self.saved("vendor_bill")
        invoice = self.saved("customer_invoice")
        require(bill and invoice and self.saved("credit_note"), "Finish the committed pilot first.")
        original_residuals = [cents(move.amount_residual) for move in (bill, invoice)]
        result = {}
        try:
            with self.env.cr.savepoint():
                order = self.saved("purchase_order")
                picking = order.picking_ids.filtered(lambda p: not p.backorder_id)
                units = self.fixture["vendor_return_test_units"]
                returned = self.return_units(picking, units)
                require(self.stocks() == [baseline[0] - units, baseline[1]], "Vendor return did not reduce WH stock.")
                result["vendor_return"] = {"units": units, "picking": document(returned), "stock": self.stocks()}
                raise DiscardVariant
        except DiscardVariant:
            pass

        try:
            with self.env.cr.savepoint():
                buy = self.env.ref("purchase_stock.route_warehouse0_buy")
                before = self.env["purchase.order"].search([("partner_id", "=", self.supplier.id)])
                point = self.env["stock.warehouse.orderpoint"].create({
                    "product_id": self.product.id, "location_id": self.secondary.lot_stock_id.id,
                    "warehouse_id": self.secondary.id, "company_id": self.company.id, "route_id": buy.id,
                    "supplier_id": self.offer.id, "trigger": "manual",
                    "product_min_qty": self.fixture["replenishment_minimum"],
                    "product_max_qty": self.fixture["replenishment_target"],
                })
                planned = point.qty_to_order
                require(planned == 3, f"Expected 3 units for replenishment, found {planned}.")
                point.action_replenish()
                rfq = self.env["purchase.order"].search([("partner_id", "=", self.supplier.id)]) - before
                rfq.ensure_one()
                require(rfq.state == "draft" and rfq.order_line.product_qty == planned, "Replenishment RFQ differs.")
                result["replenishment"] = {"units": planned, "state": rfq.state}
                raise DiscardVariant
        except DiscardVariant:
            pass

        for label, move in (("vendor_payment", bill), ("customer_payment", invoice)):
            try:
                with self.env.cr.savepoint():
                    wizard = self.env["account.payment.register"].with_context(
                        active_model="account.move", active_ids=move.ids
                    ).create({})
                    require(wizard.payment_method_line_id.payment_method_id.code == "manual",
                            "The pilot requires a manual payment method.")
                    action = wizard.action_create_payments()
                    payment = self.env["account.payment"].browse(action["res_id"])
                    require(
                        payment and payment.state == "paid" and payment.amount > 0 and cents(move.amount_residual) == 0,
                        "Manual payment did not settle the document in the temporary scenario.",
                    )
                    result[label] = {"state": payment.state, "amount_cents": cents(payment.amount)}
                    raise DiscardVariant
            except DiscardVariant:
                pass
        require(self.stocks() == baseline, "Example variants altered committed pilot stock.")
        require([cents(move.amount_residual) for move in (bill, invoice)] == original_residuals,
                "Example payments altered committed invoice balances.")
        return result

    def reconcile(self):
        purchase = self.saved("purchase_order")
        bill = self.saved("vendor_bill")
        order = self.saved("sale_order")
        invoice = self.saved("customer_invoice")
        credit = self.saved("credit_note")
        returned = self.saved("customer_return")
        canceled = self.saved("canceled_quote")
        transfer = self.saved("warehouse_transfer")
        require(all((purchase, bill, order, invoice, credit, returned, canceled, transfer)), "Pilot stages are incomplete.")
        received = sorted(purchase.picking_ids.filtered(lambda p: p.state == "done").move_ids.mapped("quantity"))
        delivered = sorted(order.picking_ids.filtered(lambda p: p.state == "done"
                                                       and p.location_dest_id.usage == "customer").move_ids.mapped("quantity"))
        return_units = sum(returned.move_ids.mapped("quantity"))
        stock = self.stocks()
        require(received == sorted(self.fixture["receipt_batches"]), "Purchase receipt split differs.")
        require(delivered == sorted(self.fixture["delivery_batches"]), "Delivery split differs.")
        require(return_units == self.fixture["customer_return_units"], "Customer return differs.")
        require(stock == [self.fixture["expected_end_primary"], self.fixture["expected_end_secondary"]],
                "Final warehouse balances differ.")
        require(order.opportunity_id == self.saved("opportunity") and canceled.state == "cancel"
                and not canceled.picking_ids, "CRM or cancellation links differ.")
        require(all(move.state == "posted" and move.currency_id == self.company.currency_id
                    for move in (bill, invoice, credit)), "Financial documents must be posted in USD.")
        require(bill in purchase.invoice_ids and invoice in order.invoice_ids and credit.reversed_entry_id == invoice,
                "Financial traceability differs.")
        require(cents(bill.amount_untaxed) == sum(received) * cents(self.offer.price), "Vendor amount differs.")
        expected_net = int(sum(delivered) - return_units) * self.fixture["sale_unit_price_cents"]
        net = cents(invoice.amount_untaxed) - cents(credit.amount_untaxed)
        tax = cents(invoice.amount_tax) - cents(credit.amount_tax)
        gross = cents(invoice.amount_total) - cents(credit.amount_total)
        require(net == expected_net and gross == net + tax, "Customer amounts do not reconcile.")
        require(all(cents(move.amount_untaxed) + cents(move.amount_tax) == cents(move.amount_total)
                    and sum(cents(line.balance) for line in move.line_ids) == 0
                    for move in (bill, invoice, credit)), "Posted amounts or journal entries do not balance.")
        return {
            "receipts_sorted": received, "deliveries_sorted": delivered, "returned": return_units,
            "net_delivered": sum(delivered) - return_units, "stock": {"WH": stock[0], "NX2": stock[1]},
            "vendor_bill_cents": {"untaxed": cents(bill.amount_untaxed), "tax": cents(bill.amount_tax),
                                  "gross": cents(bill.amount_total)},
            "net_sales_cents": {"untaxed": net, "tax": tax, "gross": gross},
            "documents": {name: document(self.saved(name)) for name in (
                "purchase_order", "vendor_bill", "warehouse_transfer", "opportunity", "sale_order",
                "customer_invoice", "customer_return", "credit_note", "canceled_quote"
            )},
        }


if "pilot_stage" in globals():
    pilot = Pilot(env, json.loads(base64.b64decode(pilot_fixture, validate=True)))
    stages = ("rfq", "purchase", "transfer", "quote", "sales", "variants", "reconcile")
    results = {stage: getattr(pilot, stage)() for stage in (stages if pilot_stage == "all" else (pilot_stage,))}
    env.cr.commit()
    print(json.dumps(results, sort_keys=True))
