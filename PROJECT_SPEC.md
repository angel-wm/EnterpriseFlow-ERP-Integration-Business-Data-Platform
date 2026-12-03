# Project specification

**Draft for Phase 0 review — not approved for implementation.** Owner-confirmed tooling decisions are recorded separately in [DECISIONS.md](DECISIONS.md).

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

## Synthetic data strategy

Proposed history: 24 months of operations, targeting several hundred thousand related records if performance permits. Prioritize referential integrity, varied scenarios and traceability over a fixed volume. Establish a baseline and measure runtime before approving volume.

Use Faker for synthetic identities and addresses, NumPy and deterministic seeded Python business rules for demand, seasonality, customer segments, delays, cancellations, returns and stock constraints. Start with a small deterministic dataset and scale gradually. Learn and validate manual Odoo workflows before automation; generate operational transactions using supported Odoo business interfaces and workflow methods rather than direct SQL writes. Validate relationships, dates, balances and replay behavior; record seeds and counts.

## Constraints and exclusions

- Use synthetic data only; no real customer data or secrets in Git or Jira.
- Target zero additional cost using local Community tooling; validate edition/API, licensing, accounting and payment limitations before commitment. No paid Odoo, dbt Cloud or Power BI sharing requirement.
- Avoid Kafka, Spark, Airflow and cloud infrastructure in initial scope unless owner approves a justified change.
- MCPs assist development and inspection; they are not required runtime dependencies.
- Preserve phase approval gates and reproducibility; no implementation before Phase 0 acceptance.

## Acceptance design

Phase 0 must establish measurable definitions of done, official version-specific feasibility evidence, test scenarios, data-grain/KPI contracts and exclusions. Proposed end-state evidence includes reproducible setup, deterministic source-to-target reconciliation, incremental/recovery tests, addon access controls, validated reporting and release documentation. Exact numerical thresholds and feature scope remain to be approved.

See [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md) and [decisions](DECISIONS.md). Jira: [EFLOW-10](https://angel231995.atlassian.net/browse/EFLOW-10), [EFLOW-12](https://angel231995.atlassian.net/browse/EFLOW-12).
