# Phase 5 API integration validation

The owner accepted Phase 5 on 2026-12-03 and authorized Phase 6. See [EFLOW-6](https://angel231995.atlassian.net/browse/EFLOW-6) and [D-014](../../DECISIONS.md).

## Source and destination contract

The [local API integration](../../integration/README.md) requests only the fields in the [model contract](../../integration/contracts.json). It covers reference data, contacts and products, locations and warehouses, purchase and sales documents, completed and pending stock movements, and accounting documents and lines. Template attributes and variant identifiers are extracted separately so each uses its own `write_date`. Many2one references retain the numeric ID. The Odoo access group grants read access only to contracted models, with company rules for pilot records and shared stock locations.

The PostgreSQL landing instance runs independently from the ERP. `raw.odoo_record` stores the contracted projection as JSONB, keyed by source origin and database, model and source ID. The loader owns its landing database with no superuser, create-database or create-role privileges. The landing stage will serve as input to the Phase 6 warehouse work.

## Incremental behavior

- Each read runs through the Odoo 19 JSON-2 `search_read` endpoint with bearer authentication. The client uses bounded timeouts and retries on transient transport errors or HTTP statuses. It stops on permanent errors. [Odoo JSON-2](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- The checkpoint uses the JSON-2 `write_date` at whole-second precision and the record ID. Odoo can sort using subsecond timestamps internally. When a page reaches a second that may span pages, the extractor reads the remainder of that second in ID order before advancing. Verification reads the authorized source independently in ID order. A fixed UTC cutoff leaves the latest two seconds for a later run, and the default incremental overlap is 120 seconds. Each page upsert and its checkpoint commit together. [PostgreSQL upsert](https://www.postgresql.org/docs/18/sql-insert.html)
- Archived records remain visible to extraction through `active_test=False`. An explicit complete ID inventory sets `missing_at` for absent source keys and retains their last payload. Missing means absent under the current identity and scope. Changes in access or a database restore require a new baseline review.
- JSON-2 issues one transaction per page. A source restore, broad permission change or recomputation without a new `write_date` calls for full comparison and reconciliation. The incremental watermark is a polling cursor, not a source change log.

## Observed results on 2026-12-03

| Check | Result |
| --- | --- |
| Dependencies and HTTP tests | CPython 3.12.10, HTTPX 0.29.0, psycopg 3.3.9 and pytest 9.2.0 installed from the checked uv lock. Eight tests passed, including same-timestamp pagination, timeout and rate-limit retries, and permanent rejection without retry. |
| Odoo access | Odoo 19 reported the expected version. The reader received HTTP 200 for a permitted read, 401 without the key, 403 for `res.users` and 403 for partner creation. |
| Full extraction | The first complete model comparison matched 288 records across 16 models. The raw business data reproduced WH 6 and NX2 2 units, the USD 955.62 vendor bill and USD 256.80 net customer amount. |
| Failure and restart | Created two synthetic contacts in one Odoo transaction with the same `write_date`. With a page size of one, a failure interrupted the second page before checkpoint commit. The first new record and its checkpoint survived. Restart recovered the second record exactly once, and the overlap replay applied zero changes. |
| Archive and deletion | Updated and archived the first test contact. Deleted the second from Odoo. A complete key inventory preserved the archived record and marked the missing key in landing instead of deleting its history. A subsequent full model replay made zero changes. |
| Final reconciliation | The final comparison matched 289 accessible records across all 16 models, including the archived QA contact. The deleted QA contact remained as one marked historical row, and the final incremental replay changed zero records. |
