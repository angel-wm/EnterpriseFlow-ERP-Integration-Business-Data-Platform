"""Execute and reconcile a deterministic portfolio month inside the isolated Odoo shell."""

import hashlib
from collections import Counter
from datetime import timedelta


def portfolio_key(value):
    return value.lower().replace("-", "_")


class PortfolioMonth:
    def __init__(self, env, plan):
        self.company = env.ref("base.main_company")
        require(env.cr.dbname == "enterpriseflow" and (
            self.company.name, self.company.country_id.code, self.company.currency_id.name
        ) == ("Nexus Distribution", "PA", "USD"), "Target must be the isolated Nexus company in USD.")
        self.env = env(context={**env.context, "allowed_company_ids": self.company.ids, "tracking_disable": True,
                                "mail_create_nosubscribe": True})
        require(not self.env["ir.model.data"].search_count([("module", "=", "enterpriseflow_pilot")]),
                "Portfolio operations cannot run in the pilot database.")
        self.plan = plan
        self.label = f"NXP-{plan['month']}"
        self.company_id = self.company.id
        self.warehouses = {row.code: row for row in self.env["stock.warehouse"].search([
            ("company_id", "=", self.company_id),
        ])}
        require(set(self.warehouses) == {"WH", "COL", "ARR", "PEN", "SAN", "DAV"},
                "Expected exactly the six portfolio warehouses.")
        self.central = self.warehouses["WH"]
        skus = {line["sku"] for week in plan["weeks"] for lines in week["purchases"].values() for line in lines}
        skus.update(sku for week in plan["weeks"] for quantities in week["transfers"].values() for sku in quantities)
        skus.update(line["sku"] for week in plan["weeks"] for sale in week["sales"] for line in sale["lines"])
        self.products = {row.default_code: row for row in self.env["product.product"].search([
            ("company_id", "=", self.company_id), ("default_code", "in", list(skus)),
        ])}
        require(self.products.keys() == skus and len(self.products) > 1, "The portfolio catalog is incomplete.")
        self.stock = Counter()
        self.expected = Counter()

    def partner(self, ref):
        return self.env.ref(f"enterpriseflow_portfolio.{portfolio_key(ref)}")

    def complete_picking(self, picking, quantities, day):
        picking.ensure_one()
        if picking.state == "draft":
            picking.action_confirm()
        picking.action_assign()
        moves = picking.move_ids.filtered(lambda move: move.state != "cancel")
        require(len(moves) == len(quantities) and set(moves.product_id.mapped("default_code")) == quantities.keys(),
                "Picking product lines differ from the plan.")
        for move in moves:
            expected = quantities[move.product_id.default_code]
            if picking.location_id.usage == "internal":
                require(move.quantity >= expected, f"Insufficient reserved stock for {move.product_id.default_code}.")
            move.quantity = expected
            move.picked = True
        action = picking.button_validate()
        if isinstance(action, dict) and action.get("res_model") == "stock.backorder.confirmation":
            self.env["stock.backorder.confirmation"].with_context(action["context"]).create({
                "pick_ids": [Command.set(picking.ids)],
            }).process_cancel_backorder()
        require(picking.state == "done" and all(
            move.quantity == quantities[move.product_id.default_code] for move in moves
        ), "Picking did not complete with the planned quantities.")
        # Completion ordinarily records wall-clock time. Set the synthetic reporting date via the ORM.
        stamp = f"{day} 12:00:00"
        picking.date_done = stamp
        moves.date = stamp
        moves.move_line_ids.date = stamp

    def post(self, move, day, untaxed):
        move.ensure_one()
        move.write({"invoice_date": day, "date": day})
        move.action_post()
        require(move.state == "posted" and move.currency_id == self.company.currency_id
                and str(move.date) == str(day), "Document did not post on the planned day in USD.")
        require(cents(move.amount_untaxed) == untaxed and cents(move.amount_total) ==
                untaxed + cents(move.amount_tax) and sum(cents(line.balance) for line in move.line_ids) == 0,
                "Posted document did not reconcile to planned USD cents.")

    def purchase(self, ref, lines, day, index):
        values = {
            "partner_id": self.partner(ref).id, "partner_ref": f"{self.label}-PO-{index:03d}",
            "company_id": self.company_id, "picking_type_id": self.central.in_type_id.id,
            "order_line": [Command.create({
                "product_id": self.products[row["sku"]].id, "product_qty": row["units"],
                "product_uom_id": self.products[row["sku"]].uom_id.id, "price_unit": row["cents"] / 100,
            }) for row in lines],
        }
        if self.company.enterpriseflow_require_purchase_justification:
            values["enterpriseflow_purchase_justification"] = "Replenish the synthetic central and regional assortment."
        order = self.env["purchase.order"].create(values)
        order.button_confirm()
        require(order.state == "purchase", "Purchase confirmation failed.")
        order.write({"date_order": f"{day} 09:00:00", "date_approve": f"{day} 10:00:00"})
        quantities = {row["sku"]: row.get("received", row["units"]) for row in lines}
        self.complete_picking(order.picking_ids, quantities, day)
        order.action_create_invoice()
        bill = order.invoice_ids
        bill.ref = order.partner_ref
        self.post(bill, day, sum(row["cents"] * quantities[row["sku"]] for row in lines))
        require(bill.move_type == "in_invoice", "Purchase bill does not match its order.")

    def transfer(self, code, quantities, day):
        source = self.central.lot_stock_id
        destination = self.warehouses[code].lot_stock_id
        picking = self.env["stock.picking"].create({
            "picking_type_id": self.central.int_type_id.id, "company_id": self.company_id,
            "location_id": source.id, "location_dest_id": destination.id, "origin": f"{self.label}-MOVE-{code}",
            "move_ids": [Command.create({
                "product_id": self.products[sku].id, "product_uom_qty": units,
                "product_uom": self.products[sku].uom_id.id, "location_id": source.id,
                "location_dest_id": destination.id,
            }) for sku, units in quantities.items()],
        })
        self.complete_picking(picking, quantities, day)

    def sale(self, sale, pricelist, index):
        day = sale["day"]
        lines = sale["lines"]
        order = self.env["sale.order"].create({
            "partner_id": self.partner(sale["customer"]).id, "warehouse_id": self.warehouses[sale["warehouse"]].id,
            "company_id": self.company_id, "pricelist_id": pricelist.id,
            "client_order_ref": f"{self.label}-SO-{index:03d}",
            "order_line": [Command.create({
                "product_id": self.products[row["sku"]].id, "product_uom_qty": row["units"],
                "product_uom_id": self.products[row["sku"]].uom_id.id, "price_unit": row["cents"] / 100,
            }) for row in lines],
        })
        order.action_confirm()
        require(order.state == "sale", "Sale confirmation failed.")
        order.date_order = f"{day} 09:00:00"
        delivery = order.picking_ids
        quantities = {row["sku"]: row.get("shipped", row["units"]) for row in lines}
        self.complete_picking(delivery, quantities, day)
        invoice = order._create_invoices()
        invoice.ref = order.client_order_ref
        self.post(invoice, day, sum(row["cents"] * quantities[row["sku"]] for row in lines))
        require(invoice in order.invoice_ids, "Sales invoice is not linked to its order.")
        if sale["return_sku"]:
            row = next(line for line in lines if line["sku"] == sale["return_sku"])
            self.return_and_credit(delivery, invoice, row, fields.Date.to_date(day) + timedelta(days=1))

    def return_and_credit(self, delivery, invoice, line, day):
        product = self.products[line["sku"]]
        wizard = self.env["stock.return.picking"].with_context(
            active_model="stock.picking", active_id=delivery.id, active_ids=delivery.ids,
        ).create({"picking_id": delivery.id})
        for row in wizard.product_return_moves:
            row.quantity = int(row.product_id == product)
        result = self.env["stock.picking"].browse(wizard.action_create_returns()["res_id"])
        self.complete_picking(result, {line["sku"]: 1}, day)
        require(result.move_ids.origin_returned_move_id in delivery.move_ids, "Return lost its original delivery.")
        reversal = self.env["account.move.reversal"].with_context(
            active_model="account.move", active_ids=invoice.ids,
        ).create({"journal_id": invoice.journal_id.id, "date": day, "reason": "Synthetic regional customer return"})
        reversal.refund_moves()
        credit = reversal.new_move_ids
        (credit.invoice_line_ids - credit.invoice_line_ids.filtered(lambda row: row.product_id == product)).unlink()
        credit.invoice_line_ids.quantity = 1
        credit.ref = f"{invoice.ref}-RETURN"
        self.post(credit, day, line["cents"])
        require(credit.reversed_entry_id == invoice, "Credit lost its original customer invoice.")

    def calculate_expected(self):
        for week in self.plan["weeks"]:
            for lines in week["purchases"].values():
                self.expected["purchase_orders"] += 1
                for row in lines:
                    received = row.get("received", row["units"])
                    self.stock["WH", row["sku"]] += received
                    self.expected["purchase_ordered_units"] += row["units"]
                    self.expected["received_units"] += received
                    self.expected["vendor_untaxed_cents"] += received * row["cents"]
            for code, quantities in week["transfers"].items():
                self.expected["transfers"] += 1
                for sku, units in quantities.items():
                    self.stock["WH", sku] -= units
                    self.stock[code, sku] += units
            for sale in week["sales"]:
                self.expected["sale_orders"] += 1
                for row in sale["lines"]:
                    returned = int(row["sku"] == sale["return_sku"])
                    shipped = row.get("shipped", row["units"])
                    units = shipped - returned
                    self.stock[sale["warehouse"], row["sku"]] -= units
                    self.expected["sale_ordered_units"] += row["units"]
                    self.expected["shipped_units"] += shipped
                    self.expected["net_delivered_units"] += units
                    self.expected["sales_untaxed_cents"] += units * row["cents"]
                    self.expected["credit_notes"] += returned
        require(min(self.stock.values()) >= 0, "Planned inventory has a negative balance.")

    def reconcile(self):
        self.env.flush_all()
        purchase = self.env["purchase.order"].search([("partner_ref", "=like", f"{self.label}-PO-%")])
        sale = self.env["sale.order"].search([("client_order_ref", "=like", f"{self.label}-SO-%")])
        transfers = self.env["stock.picking"].search([("origin", "=like", f"{self.label}-MOVE-%"),
                                                     ("state", "=", "done")])
        bills = purchase.invoice_ids.filtered(lambda row: row.state == "posted" and row.move_type == "in_invoice")
        invoices = sale.invoice_ids.filtered(lambda row: row.state == "posted" and row.move_type == "out_invoice")
        credits = self.env["account.move"].search([("reversed_entry_id", "in", invoices.ids), ("state", "=", "posted"),
                                                   ("move_type", "=", "out_refund")])
        movements = (purchase.picking_ids | sale.picking_ids | transfers).filtered(lambda row: row.state == "done")
        returns = self.env["stock.picking"].search([("return_id", "in", sale.picking_ids.ids), ("state", "=", "done")])
        deliveries = movements.filtered(lambda row: row.location_dest_id.usage == "customer")
        receipts = movements.filtered(lambda row: row.location_id.usage == "supplier")
        actual = {
            "purchase_orders": len(purchase), "sale_orders": len(sale), "transfers": len(transfers),
            "credit_notes": len(credits), "received_units": int(sum(receipts.move_ids.mapped("quantity"))),
            "purchase_ordered_units": int(sum(purchase.order_line.mapped("product_qty"))),
            "sale_ordered_units": int(sum(sale.order_line.mapped("product_uom_qty"))),
            "shipped_units": int(sum(deliveries.move_ids.mapped("quantity"))),
            "net_delivered_units": int(sum(deliveries.move_ids.mapped("quantity")) - sum(returns.move_ids.mapped("quantity"))),
            "sales_untaxed_cents": sum(cents(row.amount_untaxed) for row in invoices) - sum(cents(row.amount_untaxed) for row in credits),
            "vendor_untaxed_cents": sum(cents(row.amount_untaxed) for row in bills),
        }
        require(actual == dict(self.expected) and len(bills) == len(purchase) and len(invoices) == len(sale)
                and len(returns) == len(credits), f"Plan and Odoo totals differ: {actual!r} expected {dict(self.expected)!r}.")
        documents = bills | invoices | credits
        require(all(str(row.date).startswith(self.plan["month"]) for row in documents)
                and all(str(row.date_done).startswith(self.plan["month"]) for row in movements | returns)
                and all(str(row.date).startswith(self.plan["month"]) for row in (movements | returns).move_ids),
                "A financial or movement date fell outside the simulated month.")
        stock_by_warehouse = {}
        stocked_skus = list({sku for _, sku in self.stock})
        products = self.env["product.product"].search([
            ("company_id", "=", self.company_id), ("default_code", "in", stocked_skus),
        ])
        require(len(products) == len(stocked_skus), "A carried product is missing from the catalog.")
        for code, warehouse in self.warehouses.items():
            scoped = products.with_context(location=warehouse.lot_stock_id.id)
            observed = {product.default_code: product.qty_available for product in scoped}
            require(all(units == self.stock[code, sku] for sku, units in observed.items()), f"Stock differs for {code}.")
            stock_by_warehouse[code] = int(sum(observed.values()))
        return actual | {
            "vendor_bills": len(bills), "customer_invoices": len(invoices), "returns": len(returns),
            "products_with_activity": len(self.products), "customers_with_orders": len(sale.partner_id),
            "suppliers_with_orders": len(purchase.partner_id), "ending_stock_by_warehouse": stock_by_warehouse,
            "movement_days": len({row.date_done.date() for row in movements | returns}),
            "sales_gross_cents": sum(cents(row.amount_total) for row in invoices) - sum(cents(row.amount_total) for row in credits),
            "vendor_gross_cents": sum(cents(row.amount_total) for row in bills),
        }

    def execute_month(self):
        pricelist = self.env["product.pricelist"].search([
            ("name", "=", "Nexus Portfolio USD"), ("company_id", "=", self.company_id),
        ])
        if not pricelist:
            pricelist = self.env["product.pricelist"].create({
                "name": "Nexus Portfolio USD", "currency_id": self.company.currency_id.id, "company_id": self.company_id,
            })
        pricelist.ensure_one()
        purchase_no = sale_no = 0
        for week in self.plan["weeks"]:
            for ref, lines in week["purchases"].items():
                purchase_no += 1
                self.purchase(ref, lines, week["day"], purchase_no)
            transfer_day = fields.Date.to_date(week["day"]) + timedelta(days=1)
            for code, quantities in week["transfers"].items():
                self.transfer(code, quantities, transfer_day)
            for sale in week["sales"]:
                sale_no += 1
                self.sale(sale, pricelist, sale_no)
        return self.reconcile()

    def require_catalog_only(self):
        require(not self.env["purchase.order"].search_count([("company_id", "=", self.company_id)])
                and not self.env["sale.order"].search_count([("company_id", "=", self.company_id)]),
                "First portfolio run requires a catalog-only company.")

    def run(self, fingerprint):
        config = self.env["ir.config_parameter"].sudo()
        if self.plan.get("history_start"):
            return self.run_history_month(config, fingerprint)
        self.calculate_expected()
        key = "enterpriseflow_portfolio.month_fingerprint"
        existing = config.get_param(key)
        if existing:
            require(existing == fingerprint, "This database already has a different portfolio month. Use a fresh instance.")
            return self.reconcile() | {"replayed": True}
        self.require_catalog_only()
        summary = self.execute_month()
        config.create({"key": key, "value": fingerprint})
        return summary | {"replayed": False}

    def run_history_month(self, config, fingerprint):
        prefix = "enterpriseflow_portfolio.history"
        month = self.plan["month"]
        start = self.plan["history_start"]
        policy = self.plan.get("warehouse_policy")
        key = f"{prefix}.{month}"
        latest = config.get_param(f"{prefix}.latest")
        existing = config.get_param(key)
        if existing:
            record = json.loads(existing)
            require(record["fingerprint"] == fingerprint, f"Plan changed for the already committed month {month}.")
            return record["summary"] | {"replayed": True}
        if not latest:
            require(month == start, "Start with the first month of the history.")
            self.require_catalog_only()
            templates = self.env["product.template"].search([
                ("company_id", "=", self.company_id), ("default_code", "=like", "NXP-CAT-%"),
            ])
            templates.write({"invoice_policy": "delivery", "purchase_method": "receive"})
        else:
            previous = (fields.Date.to_date(f"{month}-01") - timedelta(days=1)).strftime("%Y-%m")
            require(latest == previous, f"Commit {previous} before generating {month}.")
            prior = json.loads(config.get_param(f"{prefix}.{previous}"))
            require((prior["start"], prior["seed"]) == (start, self.plan["seed"]), "History start or seed changed.")
            require(prior.get("warehouse_policy") == policy, "Warehouse policy changed. Use a separate history.")
            self.stock.update({(warehouse, sku): units for warehouse, sku, units in prior["stock"]})
        self.calculate_expected()
        summary = self.execute_month() | {"month": month}
        config.create({"key": key, "value": json.dumps({
            "fingerprint": fingerprint, "start": start, "seed": self.plan["seed"], "summary": summary,
            "warehouse_policy": policy,
            "stock": [(warehouse, sku, units) for (warehouse, sku), units in sorted(self.stock.items()) if units],
        })})
        config.set_param(f"{prefix}.latest", month)
        return summary | {"replayed": False}


if "portfolio_month_payload" in globals():
    payload = base64.b64decode(portfolio_month_payload, validate=True)
    fingerprint = hashlib.sha256(payload).hexdigest()
    runner = PortfolioMonth(env, json.loads(payload))
    summary = runner.run(fingerprint)
    if not summary["replayed"]:
        env.cr.commit()
    print(json.dumps(summary | {"plan_sha256": fingerprint}, sort_keys=True))
