"""Plan four weeks of deterministic sales and stock replenishment for the portfolio."""

import argparse
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from random import Random

from generate_portfolio_master_data import generate
from warehouse_profiles import plan_profile_month


def plan_month(month, seed, history_start=None):
    first_day = date.fromisoformat(f"{month}-01")
    fixture = generate(seed)
    rng = Random(seed + first_day.toordinal())
    operations = Random(seed ^ first_day.toordinal())
    customers = defaultdict(list)
    assortment = defaultdict(list)
    offers = {}
    for customer in fixture["customers"]:
        customers[customer["serving_warehouse"]].append(customer["ref"])
    for product in fixture["products"]:
        for warehouse in product["warehouse_codes"]:
            assortment[warehouse].append(product)
    for offer in fixture["offers"]:
        offers.setdefault(offer["sku"], offer)

    buyer_count = 4 if history_start and first_day.month in (3, 8, 11, 12) else 3
    buyers = {code: rng.sample(refs, buyer_count) for code, refs in customers.items()}
    weeks = []
    for week in range(4):
        restock_day = first_day + timedelta(days=1 + 7 * week)
        purchases, transfers, sales = defaultdict(Counter), defaultdict(Counter), []
        for code, refs in buyers.items():
            demand = Counter()
            for index, ref in enumerate(refs):
                selection = rng.sample(assortment[code], 2)
                lines = [
                    {"sku": row["sku"], "units": rng.randint(2, 7), "cents": row["sale_price_cents"]}
                    for row in selection
                ]
                if history_start:
                    for line in lines:
                        if first_day.month in (11, 12):
                            line["units"] += operations.randint(0, 3)
                        shortfall = operations.randint(1, min(3, line["units"] - 1)) if operations.random() < 0.19 else 0
                        line["shipped"] = line["units"] - shortfall
                demand.update({row["sku"]: row.get("shipped", row["units"]) for row in lines})
                sales.append({
                    "customer": ref, "warehouse": code, "lines": lines,
                    "day": (restock_day + timedelta(days=2 + index)).isoformat(),
                    "return_sku": lines[0]["sku"] if week == 1 and index == 0 else None,
                })
            for sku, units in demand.items():
                replenishment = units + 1
                if code != "WH":
                    transfers[code][sku] = replenishment
                purchases[offers[sku]["supplier"]][sku] += replenishment + int(code != "WH")

        purchase_lines = {
            supplier: [{"sku": sku, "units": units, "cents": offers[sku]["price_cents"]}
                       for sku, units in sorted(lines.items())]
            for supplier, lines in sorted(purchases.items())
        }
        if history_start:
            for lines in purchase_lines.values():
                for line in lines:
                    line["received"] = line["units"]
                    if operations.random() < 0.24:
                        line["units"] += operations.randint(1, max(1, line["received"] // 3))
        weeks.append({
            "day": restock_day.isoformat(),
            "purchases": purchase_lines,
            "transfers": {code: dict(sorted(lines.items())) for code, lines in transfers.items()},
            "sales": sorted(sales, key=lambda sale: sale["day"]),
        })
    plan = {"month": month, "seed": seed, "weeks": weeks}
    if history_start:
        plan["history_start"] = history_start
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", default="2026-11")
    parser.add_argument("--seed", type=int, default=20261204)
    parser.add_argument("--history-start")
    parser.add_argument("--warehouse-profiles", action="store_true")
    args = parser.parse_args()
    if args.warehouse_profiles:
        if not args.history_start:
            parser.error("--warehouse-profiles requires --history-start")
        plan = plan_profile_month(args.month, args.seed, args.history_start, generate(args.seed))
    else:
        plan = plan_month(args.month, args.seed, args.history_start)
    print(json.dumps(plan, sort_keys=True))
