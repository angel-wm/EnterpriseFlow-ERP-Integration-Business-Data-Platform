# Project specification

**Phase 0 design approved on 2026-12-03.** Work proceeds under the [phase acceptance criteria](ROADMAP.md#phase-acceptance-criteria). See [DECISIONS.md](DECISIONS.md) for owner approvals.

## Purpose

Build a portfolio project demonstrating ERP business processes, integration and data engineering using a fictional Panamanian wholesale technology-equipment distributor (working name: Nexus Distribution). Demonstrate transferable ERP concepts, not NetSuite experience or a real production deployment.

## Proposed business scenario

The distributor buys from suppliers, holds inventory in multiple warehouses and sells to business customers. Proposed master-data scale: 500 products, 15 categories, 30 suppliers, 300 customers, 3 warehouses, 12 internal locations and 8 users/roles. These are design targets, not existing records.

- Procurement: RFQ, purchase order, partial/full receipt, vendor bill, payment if supported, returns.
- Inventory: receipts, deliveries, internal transfers, replenishment, stock reconciliation.
- Sales and CRM: opportunity, quotation, sales order, delivery, invoice, cancellation, credit note and payment where supported.
- ERP customization: one justified addon (candidate: procurement control), only if a real gap remains after reviewing native functionality.
- Integration: authenticated, incremental, recoverable extraction and loading.
- Analytics: procurement, inventory, sales/fulfillment and finance reporting in Power BI.

### MVP to validate

The owner accepted this scope on 2026-12-03. See [D-008](DECISIONS.md).

Use one company, one currency (USD), two warehouses, one supplier, one business customer and one stocked product for the first manual run. The draft master-data counts above are later scale targets. The purchasing operator places and receives orders, the warehouse operator handles movements, the sales operator owns quotations and orders, and the finance operator posts invoices and credits. The extraction account reads approved records only.

| Workflow | Acceptance example |
| --- | --- |
| Purchase to receipt | Order 10 units, receive 6 and then 4, and post a vendor bill. Reconcile 10 received units and trace the bill to the purchase. |
| Inventory | Transfer 4 units to the second warehouse. Verify both location balances and that the transfer leaves total stock unchanged. |
| Sale and return | Convert an opportunity into a quotation and order. Deliver and invoice 3 units from the second warehouse, then return and credit 1. Reconcile ending stock of 8 units across both warehouses and a net sale of 2 units. |
| Finance and analytics | Match posted invoice and credit-note lines to document totals in USD, including tax. Evaluate manual payment registration separately. Keep live payments, bank feeds and statutory filings outside the MVP. |

Use synthetic identifiers for companies, products and documents. Keep an auditable link from order lines to movements and financial records. Repeat the core checks before adding a broader seed or extra process variants.

## Synthetic data strategy

Proposed history: 24 months of operations, targeting several hundred thousand related records if performance permits. Prioritize referential integrity, varied scenarios and traceability over a fixed volume. Establish a baseline and measure runtime before approving volume.

Use Faker for synthetic identities and addresses, NumPy and deterministic seeded Python business rules for demand, seasonality, customer segments, delays, cancellations, returns and stock constraints. Start with a small deterministic dataset and scale gradually. Learn and validate manual Odoo workflows before automation; generate operational transactions using supported Odoo business interfaces and workflow methods rather than direct SQL writes. Validate relationships, dates, balances and replay behavior; record seeds and counts.

### Phase 8 portfolio dataset

[EFLOW-65](https://angel231995.atlassian.net/browse/EFLOW-65) expands the pilot for the portfolio release. The implementation targets are 6 warehouses (one central and five regional), 600 customers, 60 suppliers, 25 categories and 1,500 products. Vary product availability by warehouse, supplier coverage and customer demand. Preserve the original pilot as a regression baseline.

Generate a representative month in a separate Odoo environment with activity in all six warehouses. Use repeat customer orders, supplier receipts, internal transfers, deliveries, returns and posted financial documents. Verify replay, dates, document links, stock by product and warehouse, and posted USD totals against the warehouse and Power BI.

The portfolio release uses 24 months of synthetic operations. Rotate activity across customers and products and carry reconciled stock forward between months. Include supplier shortfills, partial dispatches and linked returns. Keep original order quantities, close the unfulfilled balances on the simulated partial pickings and invoice the quantities actually received or delivered. Review all five report pages with the full history before publishing the editable project and five matching screenshots to the private repository.

## Constraints and exclusions

- Use synthetic data only; no real customer data or secrets in Git or Jira.
- Target zero additional cost using local Community tooling; validate edition/API, licensing, accounting and payment limitations before commitment. No paid Odoo, dbt Cloud or Power BI sharing requirement.
- Avoid Kafka, Spark, Airflow and cloud infrastructure in initial scope unless owner approves a justified change.
- MCPs assist development and inspection; they are not required runtime dependencies.
- Preserve phase approval gates and reproducibility; no implementation before Phase 0 acceptance.

## Acceptance design

Use the [phase acceptance criteria](ROADMAP.md#phase-acceptance-criteria) to review deliverables. The following contracts apply to the pilot and provide the starting point for warehouse and BI validation.

| Metric | Grain and calculation |
| --- | --- |
| Received units | One completed vendor receipt movement line per product and destination. Sum quantities in the product's base unit. Report supplier returns separately. |
| On-hand units | Product and internal location at the end of the reporting date. Start from the opening balance and add inbound units and subtract outbound units. Internal transfers move units between locations and contribute zero across the company. |
| Net delivered units | One completed customer shipment or return movement line per product. Sum shipments minus customer returns in the product's base unit. |
| Net invoiced sales | One posted customer invoice or credit-note product line. Sum untaxed USD amounts, with credits carrying the opposite sign. Reconcile tax and the tax-inclusive total separately at document grain. |

Use the completed movement date for stock and fulfillment and the accounting date for financial reporting. For the pilot, require zero quantity variance against Odoo in base units and USD totals that match the posted documents to the cent.

See [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md) and [decisions](DECISIONS.md). Jira: [EFLOW-10](https://angel231995.atlassian.net/browse/EFLOW-10), [EFLOW-12](https://angel231995.atlassian.net/browse/EFLOW-12).
