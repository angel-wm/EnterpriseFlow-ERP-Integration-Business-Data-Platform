# Phase 2 master-data validation

The owner accepted Phase 2 on 2026-12-03. See [EFLOW-3](https://angel231995.atlassian.net/browse/EFLOW-3) and [D-011](../../DECISIONS.md).

The Nexus Distribution pilot uses seed `20261203`. The current dataset covers the approved manual pilot. Larger catalog and warehouse counts remain later scale targets.

## Generate, import and reconcile

Run from the repository root with [local Odoo](../../infrastructure/README.md) healthy and CPython 3.12.10 available. The [uv lockfile](../../simulation/uv.lock) resolves Faker 40.69.0, NumPy 2.5.5 and tzdata 2026.6. uv installs them in the simulation's local `.venv`.

```powershell
uv sync --project simulation --locked --no-python-downloads
uv run --project simulation --locked python simulation/generate_master_data.py
pwsh -NoProfile -File simulation/import-master-data.ps1
pwsh -NoProfile -File simulation/import-master-data.ps1 -VerifyOnly
```

The import uses the Odoo shell and ORM with a single commit after reconciliation. Imported records have stable external IDs under `enterpriseflow_pilot`. An existing record without the expected external ID blocks import if it has the same business key. The import separately recognizes the existing warehouse and unit by their Odoo external IDs. Verification checks values and relationships without committing.

## Data dictionary and reconciled counts

| Entity | Pilot key and relationship | Odoo model | Count |
| --- | --- | --- | --- |
| Category | `category_network`, assigned to the pilot product | `product.category` | 1 |
| Partners | `NX-SUPPLIER-001` and `NX-CUSTOMER-001`, both with synthetic emails under `.invalid` | `res.partner` | 2 |
| Warehouses | Existing `WH` and new `NX2`, both assigned to Nexus Distribution | `stock.warehouse` | 2 |
| Internal locations | One named bin under the stock location of each warehouse | `stock.location` | 2 |
| Product | `NX-NET-001`, one stocked switch assigned to the pilot category | `product.template` | 1 |
| Unit | Existing `uom.product_uom_unit`, used by the stocked switch | `uom.uom` | 1 |
| Supplier offer | Links the pilot supplier to the switch with a seeded USD price in cents | `product.supplierinfo` | 1 |

## Observed results on 2026-12-03

- The locked environment ran with CPython 3.12.10. Repeated generation with seed `20261203` produced identical JSON and SHA-256 `70dccb0203a5f3d3d5dff233690c538cc2370c03dee69e67922fbbf42b079f74`. Seed `20261204` produced a different fixture.
- The first import created 8 managed records and reused the default warehouse and unit. Replay preserved the record IDs with 0 inserts, 0 updates and 8 unchanged records. A separate verification-only run reconciled the counts and relationships above.
- Validation rejected a missing warehouse reference, a repeated fixture ID, changed ERP field expectations and a duplicate ERP SKU. The duplicate test used a savepoint and verified that earlier writes in the test transaction rolled back.
- The stocked switch had zero sales lines, purchase lines and stock movements after validation. The manual transaction pilot belongs to Phase 3.
