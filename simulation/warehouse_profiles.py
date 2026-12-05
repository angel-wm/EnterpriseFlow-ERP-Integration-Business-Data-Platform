"""Plan sales and stock replenishment for the six portfolio warehouses."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from random import Random


# Weekly orders, core assortment size, reserve, review interval, product family.
PROFILES = {
    "WH": (4, 700, 4, 1, None),
    "COL": (5, 260, 4, 1, "networking"),
    "ARR": (4, 185, 3, 1, "compute"),
    "PEN": (2, 95, 2, 3, "peripherals"),
    "SAN": (3, 145, 3, 2, "infrastructure"),
    "DAV": (4, 210, 3, 2, "storage"),
}


def month_after(month):
    return (month.replace(day=28) + timedelta(days=4)).replace(day=1)


def build_sales_calendar(first, through, fixture, seed):
    assortment_rng = Random(seed)
    families = {row["code"]: row["family"] for row in fixture["categories"]}
    customers = defaultdict(list)
    for customer in fixture["customers"]:
        customers[customer["serving_warehouse"]].append(customer["ref"])

    assortment = {}
    for code, (_, core_size, _, _, specialty) in PROFILES.items():
        eligible = [row for row in fixture["products"] if code in row["warehouse_codes"]]
        assortment_rng.shuffle(eligible)
        eligible.sort(key=lambda row: (
            families[row["category"]] != specialty,
            {"high": 0, "standard": 1, "specialty": 2}[row["demand"]],
        ))
        assortment[code] = (eligible[:core_size], eligible[core_size:])

    calendar = []
    month = first
    while month <= through:
        rng = Random(seed ^ month.toordinal())
        peak = month.month in (3, 8, 11, 12)
        return_probability = rng.uniform(0.025, 0.14)
        for week in range(4):
            day = month + timedelta(days=1 + 7 * week)
            sales, committed, demand = [], defaultdict(Counter), defaultdict(Counter)
            for code, (weekly_orders, _, _, _, _) in PROFILES.items():
                core, alternate = assortment[code]
                order_count = weekly_orders + peak
                extra_order = code != "WH" and rng.random() < 0.12
                buyers = rng.sample(customers[code], order_count + extra_order)
                for index, customer in enumerate(buyers):
                    products = rng.sample(core if rng.random() < 0.86 else alternate, 2)
                    lines = []
                    for product in products:
                        ordered = rng.randint(2, 7) + (rng.randint(0, 3) if peak else 0)
                        shortfall = rng.randint(1, min(3, ordered - 1)) if rng.random() < 0.19 else 0
                        lines.append({
                            "sku": product["sku"], "units": ordered,
                            "shipped": ordered - shortfall, "cents": product["sale_price_cents"],
                        })
                    quantities = {line["sku"]: line["shipped"] for line in lines}
                    demand[code].update(quantities)
                    if index < order_count:
                        committed[code].update(quantities)
                    sales.append({
                        "customer": customer, "warehouse": code, "lines": lines,
                        "day": (day + timedelta(days=2 + index % 3)).isoformat(),
                        "return_sku": rng.choice(lines)["sku"] if rng.random() < return_probability else None,
                    })
            calendar.append((day, sales, committed, demand))
        month = month_after(month)
    core_skus = {code: {row["sku"] for row in parts[0]} for code, parts in assortment.items()}
    return calendar, core_skus


def plan_profile_month(month, seed, history_start, fixture):
    target = date.fromisoformat(f"{month}-01")
    first = date.fromisoformat(f"{history_start}-01")
    if first > target:
        raise ValueError("The history start must precede or equal the planned month.")
    # Always plan one month ahead so extending the run leaves earlier plans identical.
    calendar, core = build_sales_calendar(first, month_after(target), fixture, seed)
    offers = {}
    for offer in fixture["offers"]:
        offers.setdefault(offer["sku"], offer)
    central_targets = {
        row["sku"]: PROFILES["WH"][2] if row["sku"] in core["WH"] else
        (1 if row["demand"] == "specialty" else 2)
        for row in fixture["products"]
    }
    stock = defaultdict(Counter)
    weeks = []
    for index, (day, sales, _, demand) in enumerate(calendar):
        if day >= month_after(target):
            break
        transfers = {}
        outbound = demand["WH"].copy()
        for code, (_, _, reserve, interval, _) in PROFILES.items():
            if code == "WH":
                continue
            scheduled = index % interval == 0
            required = demand[code].copy()
            if scheduled:
                for _, _, committed, _ in calendar[index + 1:index + interval]:
                    required.update(committed[code])
            replenished = required.keys() | core[code] if scheduled else required.keys()
            quantities = {}
            for sku in sorted(replenished):
                remaining = stock[code][sku] - required[sku]
                if scheduled and sku in core[code] and remaining < max(1, reserve // 2):
                    quantities[sku] = reserve - remaining
                elif remaining < 0:
                    quantities[sku] = -remaining
            if quantities:
                transfers[code] = quantities
                outbound.update(quantities)
                stock[code].update(quantities)

        purchases = defaultdict(list)
        receipt_rng = Random(seed + day.toordinal())
        for sku, reserve in central_targets.items():
            remaining = stock["WH"][sku] - outbound[sku]
            if remaining < max(1, reserve // 2):
                received = reserve - remaining
                ordered = received
                if receipt_rng.random() < 0.24:
                    ordered += receipt_rng.randint(1, max(1, received // 3))
                offer = offers[sku]
                purchases[offer["supplier"]].append({
                    "sku": sku, "units": ordered, "received": received, "cents": offer["price_cents"],
                })
                stock["WH"][sku] += received
        for quantities in transfers.values():
            stock["WH"].subtract(quantities)
        for code, units in demand.items():
            stock[code].subtract(units)
        for sale in sales:
            if sale["return_sku"]:
                stock[sale["warehouse"]][sale["return_sku"]] += 1
        if any(units < 0 for balances in stock.values() for units in balances.values()):
            raise ValueError(f"Negative available stock at weekly close on {day}.")
        if day >= target:
            weeks.append({
                "day": day.isoformat(), "purchases": dict(sorted(purchases.items())),
                "transfers": transfers, "sales": sorted(sales, key=lambda sale: sale["day"]),
            })
    return {
        "month": month, "seed": seed, "history_start": history_start,
        "warehouse_policy": "regional-profiles-v1", "weeks": weeks,
    }
