"""Print the deterministic Nexus Distribution portfolio master-data fixture."""

import argparse
import json

from numpy.random import default_rng


WAREHOUSES = (
    ("WH", "Panama City", "central"),
    ("COL", "Colon", "regional"),
    ("ARR", "Arraijan", "regional"),
    ("PEN", "Penonome", "regional"),
    ("SAN", "Santiago", "regional"),
    ("DAV", "David", "regional"),
)

# Each supplier specializes in one family. Categories define wholesale price ranges in USD cents.
PRODUCT_FAMILIES = {
    "networking": (
        ("Ethernet switches", 4500, 65000), ("Routers", 3500, 58000),
        ("Wireless access points", 6000, 39000), ("Network adapters", 1200, 8500),
        ("Firewalls", 14000, 125000),
    ),
    "compute": (
        ("Laptops", 28000, 145000), ("Desktop PCs", 23000, 120000),
        ("Mini PCs", 15500, 65000), ("Workstations", 62000, 260000),
        ("Servers", 75000, 345000),
    ),
    "storage": (
        ("Solid-state drives", 2400, 38000), ("Hard disk drives", 3500, 42000),
        ("NAS enclosures", 16000, 94000), ("Storage controllers", 8500, 54000),
        ("Backup appliances", 24000, 165000),
    ),
    "peripherals": (
        ("Monitors", 8200, 53000), ("Keyboards", 950, 11900),
        ("Mice", 650, 8500), ("Docking stations", 3800, 22000),
        ("Business headsets", 1800, 19500),
    ),
    "infrastructure": (
        ("UPS units", 6800, 97000), ("Power distribution units", 4200, 39000),
        ("Equipment racks", 7800, 185000), ("Patch panels", 1500, 18000),
        ("Network cabling", 350, 22500),
    ),
}


def generate(seed: int) -> dict:
    rng = default_rng(seed)
    warehouses = [
        {"code": code, "city": city, "role": role} for code, city, role in WAREHOUSES
    ]
    customers = []
    for code, city, _ in WAREHOUSES:
        for number in range(1, 101):
            segment = str(rng.choice(["reseller", "integrator", "business"], p=[0.25, 0.25, 0.5]))
            ref = f"NXP-C-{code}-{number:03d}"
            customers.append({
                "ref": ref, "name": f"{city} {segment} {number:03d}",
                "segment": segment, "serving_warehouse": code, "city": city,
            })

    suppliers, categories, products, offers = [], [], [], []
    for family, category_ranges in PRODUCT_FAMILIES.items():
        specialists = []
        for number in range(1, 13):
            ref = f"NXP-S-{family.upper()}-{number:02d}"
            supplier = {"ref": ref, "name": f"{family.title()} Supply {number:02d}",
                        "family": family, "lead_days": int(rng.integers(3, 22))}
            specialists.append(supplier)
            suppliers.append(supplier)

        for name, minimum_cents, maximum_cents in category_ranges:
            category_number = len(categories) + 1
            category_code = f"CAT-{category_number:02d}"
            categories.append({"code": category_code, "name": name, "family": family})
            product_count = 34 + 2 * category_number
            for number in range(1, product_count + 1):
                sku = f"NXP-{category_code}-{number:03d}"
                demand = str(rng.choice(["high", "standard", "specialty"], p=[0.23, 0.52, 0.25]))
                regional_count = {"high": 5, "standard": 2, "specialty": 0}[demand]
                regional = rng.choice(warehouses[1:], size=regional_count, replace=False)
                cost_cents = int(rng.integers(minimum_cents, maximum_cents + 1))
                products.append({
                    "sku": sku, "name": f"{name} NX-{category_number:02d}-{number:03d}",
                    "category": category_code, "demand": demand,
                    "warehouse_codes": [warehouses[0]["code"], *sorted(row["code"] for row in regional)],
                    "sale_price_cents": cost_cents * 135 // 100,
                })
                selected = [specialists[(number - 1) % len(specialists)]]
                if demand == "high":
                    selected.append(specialists[(number + 4) % len(specialists)])
                for index, supplier in enumerate(selected):
                    offers.append({
                        "sku": sku, "supplier": supplier["ref"],
                        "price_cents": cost_cents * (100 + 6 * index) // 100,
                    })

    return {
        "schema": 1, "seed": seed, "warehouses": warehouses, "customers": customers,
        "suppliers": suppliers, "categories": categories, "products": products, "offers": offers,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261204)
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("--seed must be nonnegative")
    print(json.dumps(generate(args.seed), ensure_ascii=True, sort_keys=True))
