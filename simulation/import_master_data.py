"""Load the pilot fixture through Odoo's ORM in one transaction."""

import base64
import hashlib
import json
import re
from collections import Counter


def validate(fixture):
    if fixture["schema"] != 1 or fixture["unit_xmlid"] != "uom.product_uom_unit":
        raise ValueError("Unsupported fixture schema or unit.")
    partners = fixture["partners"]
    warehouses = fixture["warehouses"]
    locations = fixture["locations"]
    if sorted(row["role"] for row in partners) != ["customer", "supplier"]:
        raise ValueError("The pilot requires one supplier and one customer.")
    if len(warehouses) != 2 or len(locations) != 2:
        raise ValueError("The pilot requires two warehouses and two locations.")
    rows = partners + warehouses + locations + [fixture["category"], fixture["product"], fixture["offer"]]
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids) or any(not re.fullmatch("[a-z][a-z0-9_]*", key) for key in ids):
        raise ValueError("Fixture IDs must be valid and unique.")
    if any(not row["name"].strip() for row in rows if "name" in row):
        raise ValueError("Names cannot be empty.")
    if len({row["ref"] for row in partners}) != 2 or any(
        not row["ref"].startswith("NX-") or not row["email"].endswith("@nexus-pilot.invalid")
        for row in partners
    ):
        raise ValueError("Partners must have distinct synthetic identities.")
    if not fixture["product"]["sku"].startswith("NX-"):
        raise ValueError("The product requires a synthetic SKU.")
    if sorted(row["warehouse"] for row in locations) != sorted(row["id"] for row in warehouses):
        raise ValueError("Locations must reference each pilot warehouse exactly once.")
    if {row["code"] for row in warehouses} != {"WH", "NX2"}:
        raise ValueError("Warehouse codes must be WH and NX2.")
    if any(row.get("existing_xmlid") != ("stock.warehouse0" if row["code"] == "WH" else None) for row in warehouses):
        raise ValueError("Only the default warehouse may be reused.")
    offer = fixture["offer"]
    suppliers = {row["id"] for row in partners if row["role"] == "supplier"}
    if offer["supplier"] not in suppliers or offer["product"] != fixture["product"]["id"]:
        raise ValueError("The offer must reference the pilot supplier and product.")
    if type(offer["price_cents"]) is not int or offer["price_cents"] <= 0:
        raise ValueError("The supplier price must be positive USD cents.")


def fixture_upserter(env, module, loaded, changes, *, verify_only):
    data = env["ir.model.data"]

    def upsert(key, model_name, values, domain, *, minimum_fields=()):
        model = env[model_name].with_context(active_test=False, tracking_disable=True)
        external = data.search([("module", "=", module), ("name", "=", key)])
        if external and external.model != model_name:
            raise ValueError(f"External ID {key} belongs to a different model.")
        record = model.browse(external.res_id).exists() if external else model.browse()
        if external and not record:
            raise ValueError(f"External ID {key} points to a missing record.")
        candidates = model.search(domain)
        if candidates - record:
            raise ValueError(f"Unmanaged or duplicate business key for {key}.")
        if record:
            differences = {}
            for name, value in values.items():
                current = record[name].id if model._fields[name].type == "many2one" else record[name]
                differs = current < value if name in minimum_fields else current != value
                if differs:
                    differences[name] = value
            if differences and verify_only:
                raise ValueError(f"ERP values differ from the fixture for {key}: {', '.join(differences)}.")
            if differences:
                record.write(differences)
            changes["updated" if differences else "unchanged"] += 1
        else:
            if verify_only:
                raise ValueError(f"Missing ERP record for {key}.")
            record = model.create(values)
            data.create({"module": module, "name": key, "model": model_name, "res_id": record.id})
            changes["created"] += 1
        loaded[key] = record
        return record

    return upsert


def import_fixture(env, fixture, *, verify_only=False):
    validate(fixture)
    company = env.ref("base.main_company")
    if env.cr.dbname != "enterpriseflow" or (company.name, company.country_id.code, company.currency_id.name) != (
        "Nexus Distribution", "PA", "USD"
    ):
        raise ValueError("Target must be the Nexus Distribution pilot database.")

    data = env["ir.model.data"]
    changes = Counter()
    loaded = {}
    upsert = fixture_upserter(env, "enterpriseflow_pilot", loaded, changes, verify_only=verify_only)
    unit = env.ref(fixture["unit_xmlid"])
    category = fixture["category"]
    category_record = upsert(category["id"], "product.category", {"name": category["name"]},
                             [("name", "=", category["name"]), ("parent_id", "=", False)])
    for partner in fixture["partners"]:
        upsert(partner["id"], "res.partner", {
            "name": partner["name"], "ref": partner["ref"], "email": partner["email"],
            "is_company": True, "company_id": company.id, "country_id": company.country_id.id,
            "supplier_rank": int(partner["role"] == "supplier"),
            "customer_rank": int(partner["role"] == "customer"),
        }, [("ref", "=", partner["ref"])], minimum_fields=("supplier_rank", "customer_rank"))

    for warehouse in fixture["warehouses"]:
        key, code = warehouse["id"], warehouse["code"]
        if warehouse.get("existing_xmlid"):
            record = env.ref(warehouse["existing_xmlid"])
            if record.company_id != company or record.code != code or not record.active:
                raise ValueError("The default Nexus warehouse does not match the fixture.")
            loaded[key] = record
        else:
            upsert(key, "stock.warehouse", {"name": warehouse["name"], "code": code, "company_id": company.id},
                   [("company_id", "=", company.id), ("code", "=", code)])
    for location in fixture["locations"]:
        parent = loaded[location["warehouse"]].lot_stock_id
        upsert(location["id"], "stock.location", {
            "name": location["name"], "location_id": parent.id, "usage": "internal", "company_id": company.id,
        }, [("location_id", "=", parent.id), ("name", "=", location["name"])])

    product = fixture["product"]
    template = upsert(product["id"], "product.template", {
        "name": product["name"], "default_code": product["sku"], "type": "consu",
        "is_storable": True, "uom_id": unit.id, "categ_id": category_record.id, "company_id": company.id,
    }, [("default_code", "=", product["sku"])])
    offer = fixture["offer"]
    supplier = loaded[offer["supplier"]]
    offer_record = upsert(offer["id"], "product.supplierinfo", {
        "partner_id": supplier.id, "product_tmpl_id": template.id, "company_id": company.id,
        "currency_id": company.currency_id.id, "price": offer["price_cents"] / 100,
    }, [("partner_id", "=", supplier.id), ("product_tmpl_id", "=", template.id)])
    env.flush_all()
    if offer_record.partner_id != supplier or offer_record.product_tmpl_id != template or template.uom_id != unit:
        raise ValueError("Imported ERP links do not match the fixture.")

    owned = sum(changes.values())
    if data.search_count([("module", "=", "enterpriseflow_pilot")]) != owned:
        raise ValueError("ERP record count differs from the fixture.")
    return {
        "changes": {action: changes[action] for action in ("created", "updated", "unchanged")},
        "records": {key: {"model": record._name, "id": record.id} for key, record in loaded.items()},
        "categories": 1, "partners": len(fixture["partners"]), "warehouses": len(fixture["warehouses"]),
        "internal_locations": len(fixture["locations"]), "products": 1, "supplier_offers": 1,
        "reused_units": 1,
    }


if "fixture_base64" in globals():
    payload = base64.b64decode(fixture_base64, validate=True)
    report = import_fixture(env, json.loads(payload), verify_only=verify_only)
    report["sha256"] = hashlib.sha256(payload).hexdigest()
    if not verify_only:
        env.cr.commit()
    print(json.dumps(report, sort_keys=True))
