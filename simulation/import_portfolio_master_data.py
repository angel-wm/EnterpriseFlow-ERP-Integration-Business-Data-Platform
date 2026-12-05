"""Load the portfolio catalog through the ORM alongside the shared fixture upserter."""


def fixture_rows(fixture, table, key, pattern):
    rows = fixture[table]
    keyed = {row[key]: row for row in rows}
    if not rows or len(rows) != len(keyed) or any(not re.fullmatch(pattern, value) for value in keyed):
        raise ValueError(f"Invalid or duplicate keys in {table}.")
    return keyed


def load_portfolio_fixture(env, fixture, *, verify_only):
    company = env.ref("base.main_company")
    if env.cr.dbname != "enterpriseflow" or (company.name, company.country_id.code, company.currency_id.name) != (
        "Nexus Distribution", "PA", "USD"
    ):
        raise ValueError("Target must be the isolated Nexus Distribution database in USD.")
    data = env["ir.model.data"]
    if data.search_count([("module", "=", "enterpriseflow_pilot")]):
        raise ValueError("Portfolio catalog cannot be loaded into the pilot database.")
    if fixture["schema"] != 1:
        raise ValueError("Unsupported portfolio fixture schema.")

    warehouses = fixture_rows(fixture, "warehouses", "code", r"[A-Z]{2,5}")
    customers = fixture_rows(fixture, "customers", "ref", r"NXP-C-[A-Z]+-\d{3}")
    suppliers = fixture_rows(fixture, "suppliers", "ref", r"NXP-S-[A-Z]+-\d{2}")
    categories = fixture_rows(fixture, "categories", "code", r"CAT-\d{2}")
    products = fixture_rows(fixture, "products", "sku", r"NXP-CAT-\d{2}-\d{3}")
    offers = fixture["offers"]
    offer_keys = {(row["sku"], row["supplier"]) for row in offers}
    if {code for code, row in warehouses.items() if row["role"] == "central"} != {"WH"}:
        raise ValueError("WH must be the only central warehouse.")
    if any(row["serving_warehouse"] not in warehouses for row in customers.values()):
        raise ValueError("Customer references an unknown warehouse.")
    for row in products.values():
        if row["category"] not in categories or not set(row["warehouse_codes"]) <= warehouses.keys():
            raise ValueError(f"Invalid assortment or category for {row['sku']}.")
        if "WH" not in row["warehouse_codes"] or type(row["sale_price_cents"]) is not int:
            raise ValueError(f"Invalid sale price or missing central assortment for {row['sku']}.")
    if len(offer_keys) != len(offers) or {sku for sku, _ in offer_keys} != products.keys():
        raise ValueError("Every product must have at least one distinct supplier offer.")
    for offer in offers:
        product = products[offer["sku"]]
        supplier = suppliers.get(offer["supplier"])
        price = offer["price_cents"]
        if not supplier or supplier["family"] != categories[product["category"]]["family"]:
            raise ValueError(f"Invalid supplier for {offer['sku']}.")
        if type(price) is not int or not 0 < price < product["sale_price_cents"]:
            raise ValueError(f"Invalid offer price for {offer['sku']}.")

    central = env.ref("stock.warehouse0")
    if central.company_id != company or central.code != "WH" or not central.active:
        raise ValueError("The default warehouse does not match the Nexus central warehouse.")
    module = "enterpriseflow_portfolio"
    loaded = {"warehouse_wh": central}
    changes = Counter()
    upsert = fixture_upserter(env, module, loaded, changes, verify_only=verify_only)
    unit = env.ref("uom.product_uom_unit")
    warehouse_records = {"WH": central}
    for code, row in warehouses.items():
        if code == "WH":
            continue
        warehouse_records[code] = upsert(f"warehouse_{code.lower()}", "stock.warehouse", {
            "name": f"Nexus {row['city']}", "code": code, "company_id": company.id, "active": True,
        }, [("company_id", "=", company.id), ("code", "=", code)])

    partner_records = {}
    for partners, is_supplier in ((customers, False), (suppliers, True)):
        # Odoo increments these ranks as transactions are recorded. Seed a minimum of one.
        rank = "supplier_rank" if is_supplier else "customer_rank"
        for ref, row in partners.items():
            partner_records[ref] = upsert(ref.lower().replace("-", "_"), "res.partner", {
                "name": row["name"], "ref": ref, "city": row.get("city", False),
                "email": f"{ref.lower()}@nexus-portfolio.invalid", "is_company": True,
                "company_id": company.id, "country_id": company.country_id.id, "active": True, rank: 1,
            }, [("ref", "=", ref)], minimum_fields=(rank,))

    category_records = {}
    for code, row in categories.items():
        name = f"Nexus Portfolio {row['name']}"
        category_records[code] = upsert(code.lower().replace("-", "_"), "product.category", {
            "name": name,
        }, [("name", "=", name), ("parent_id", "=", False)])
    templates = {}
    for sku, row in products.items():
        templates[sku] = upsert(sku.lower().replace("-", "_"), "product.template", {
            "name": row["name"], "default_code": sku, "type": "consu", "is_storable": True,
            "uom_id": unit.id, "categ_id": category_records[row["category"]].id,
            "company_id": company.id, "list_price": row["sale_price_cents"] / 100,
            "active": True, "sale_ok": True, "purchase_ok": True,
        }, [("default_code", "=", sku)])
    for row in offers:
        sku, supplier = row["sku"], row["supplier"]
        key = f"offer_{sku}_{supplier}".lower().replace("-", "_")
        partner = partner_records[supplier]
        template = templates[sku]
        upsert(key, "product.supplierinfo", {
            "partner_id": partner.id, "product_tmpl_id": template.id, "company_id": company.id,
            "currency_id": company.currency_id.id, "price": row["price_cents"] / 100,
            "delay": suppliers[supplier]["lead_days"],
        }, [("partner_id", "=", partner.id), ("product_tmpl_id", "=", template.id)])

    env.flush_all()
    if data.search_count([("module", "=", module)]) != sum(changes.values()):
        raise ValueError("Managed ERP record count differs from the portfolio fixture.")
    if any(not warehouse.lot_stock_id for warehouse in warehouse_records.values()):
        raise ValueError("One or more warehouses have no internal stock location.")
    record_ids = json.dumps({key: record.id for key, record in loaded.items()}, sort_keys=True)
    return {
        "changes": {action: changes[action] for action in ("created", "updated", "unchanged")},
        "warehouses": len(warehouses), "customers": len(customers), "suppliers": len(suppliers),
        "categories": len(categories), "products": len(products), "supplier_offers": len(offers),
        "record_ids_sha256": hashlib.sha256(record_ids.encode()).hexdigest(),
    }


if "portfolio_fixture_base64" in globals():
    payload = base64.b64decode(portfolio_fixture_base64, validate=True)
    report = load_portfolio_fixture(env, json.loads(payload), verify_only=verify_only)
    report["fixture_sha256"] = hashlib.sha256(payload).hexdigest()
    if not verify_only:
        env.cr.commit()
    print(json.dumps(report, sort_keys=True))
