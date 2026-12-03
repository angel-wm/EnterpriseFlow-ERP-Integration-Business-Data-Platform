# Local API integration

The integration reads a synthetic Odoo Community 19 instance through JSON-2 and writes to an independent PostgreSQL 18.7 landing database. Run these commands from the repository root with the [local ERP](../infrastructure/README.md) healthy and CPython 3.12.10 available.

```powershell
uv sync --project integration --locked --no-python-downloads
pwsh -NoProfile -File integration/setup-local.ps1
uv run --project integration --locked python integration/extract.py full
uv run --project integration --locked python integration/extract.py incremental
uv run --project integration --locked python integration/extract.py verify
```

Setup creates a restricted Odoo reader, stores its seven-day key in the ignored secrets directory, and starts PostgreSQL on `127.0.0.1:55432`. Keep the same PostgreSQL passwords while reusing its volume. Run the setup again to rotate the Odoo key. Set `ENTERPRISEFLOW_ODOO_URL` or `ENTERPRISEFLOW_LANDING_PORT` when using nondefault local ports.

Use `--model res.partner` to target one model and `--page-size` to change the page size. Use `--inventory` when you want to compare every accessible source ID for the selected models and mark absent rows. Treat the inventory as valid only for the established source scope and identity.

```powershell
uv run --project integration --locked python integration/extract.py incremental --model res.partner --inventory
uv run --project integration --locked pytest integration/test_odoo_api.py -q
```

`--fail-page N` injects a failure after the page upsert and before the checkpoint commit. It requires a single model. Run the same extraction again without that flag to recover.

See the [Phase 5 evidence](../docs/validation/phase-5.md) for model scopes, checkpoint behavior and the verification results.
