"""Print the deterministic, synthetic Nexus Distribution pilot fixture."""

import argparse
import json

from faker import Faker
from numpy.random import default_rng


def generate(seed: int) -> dict:
    fake = Faker("es_MX")
    fake.seed_instance(seed)
    rng = default_rng(seed)
    return {
        "schema": 1,
        "seed": seed,
        "unit_xmlid": "uom.product_uom_unit",
        "category": {"id": "category_network", "name": "Nexus Pilot Networking"},
        "partners": [
            {
                "id": f"partner_{role}",
                "ref": f"NX-{role.upper()}-001",
                "name": f"Synthetic {role.title()} | {fake.company()}",
                "email": f"{role}@nexus-pilot.invalid",
                "role": role,
            }
            for role in ("supplier", "customer")
        ],
        "warehouses": [
            {"id": "warehouse_primary", "code": "WH", "existing_xmlid": "stock.warehouse0"},
            {"id": "warehouse_secondary", "code": "NX2", "name": "Nexus Pilot West"},
        ],
        "locations": [
            {"id": "location_primary", "name": "Nexus Pilot Receiving", "warehouse": "warehouse_primary"},
            {"id": "location_secondary", "name": "Nexus Pilot Dispatch", "warehouse": "warehouse_secondary"},
        ],
        "product": {"id": "product_switch", "sku": "NX-NET-001", "name": "Nexus Pilot 8-Port Switch"},
        "offer": {
            "id": "offer_switch",
            "product": "product_switch",
            "supplier": "partner_supplier",
            "price_cents": int(rng.integers(6500, 9001)),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261203)
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("--seed must be nonnegative")
    print(json.dumps(generate(args.seed), ensure_ascii=True, sort_keys=True))
