import argparse
import json
import logging
import os
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import psycopg

from landing import Landing
from odoo_api import OdooAPI

ROOT = Path(__file__).resolve().parent
SECRETS = ROOT.parent / "infrastructure" / "secrets"
CONTRACTS = json.loads((ROOT / "contracts.json").read_text(encoding="utf-8"))
LOG = logging.getLogger("enterpriseflow")


def model_fields(model):
    return ["id", "write_date", *CONTRACTS[model]["fields"]]


def read_secret(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.txt", name):
        raise ValueError("Use a local secret filename ending in .txt.")
    value = (SECRETS / name).read_text(encoding="utf-8").strip()
    if not value:
        raise ValueError("A required secret file is empty.")
    return value


def source_url():
    url = os.environ.get("ENTERPRISEFLOW_ODOO_URL", "http://127.0.0.1:8069").rstrip("/")
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.path or parts.query or parts.fragment or parts.username or parts.password:
        raise ValueError("Use an Odoo origin URL, without credentials or a path.")
    if parts.scheme == "http" and parts.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("HTTP is only supported for the loopback ERP.")
    return url


def sync_model(api, landing, model, cutoff, args):
    saved = landing.checkpoint(model) if args.mode == "incremental" else None
    start = (saved[0] - timedelta(seconds=args.overlap), 0) if saved else None
    seen = changed = pages = 0
    for rows, cursor in api.pages(model, model_fields(model), cutoff, args.page_size, start):
        pages += 1
        changed += landing.load(model, rows, cursor, fail=pages == args.fail_page)
        seen += len(rows)
    missing = landing.mark_missing(model, list(api.inventory(model, args.page_size))) if args.inventory else 0
    return {"model": model, "pages": pages, "seen": seen, "changed": changed, "missing": missing}


def verify_model(api, landing, model, cutoff, page_size):
    expected = {
        row["id"]: row
        for rows in api.snapshot(model, model_fields(model), cutoff, page_size)
        for row in rows
    }
    actual = landing.present(model, cutoff)
    if actual != expected:
        raise RuntimeError(f"{model}: landed data differs from the current source snapshot.")
    return {"model": model, "matched": len(expected)}


def main():
    parser = argparse.ArgumentParser(description="Read Odoo JSON-2 into local PostgreSQL.")
    parser.add_argument("mode", choices=["full", "incremental", "verify"])
    parser.add_argument("--model", choices=CONTRACTS)
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--overlap", type=int, default=120, metavar="SECONDS")
    parser.add_argument("--inventory", action="store_true", help="Mark missing IDs after a complete source inventory.")
    parser.add_argument("--fail-page", type=int, help="Inject a rollback before this page's checkpoint in one model.")
    args = parser.parse_args()
    if not 1 <= args.page_size <= 1000 or not 0 <= args.overlap <= 86400:
        parser.error("page size or overlap is outside the supported range.")
    if args.fail_page is not None and (not args.model or args.mode == "verify" or args.fail_page < 1):
        parser.error("--fail-page requires a load operation on one model and a positive page number.")
    if args.inventory and args.mode == "verify":
        parser.error("--inventory requires a load operation.")

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    origin = source_url()
    database = "enterpriseflow"
    key_file = os.environ.get("ENTERPRISEFLOW_ODOO_KEY_FILE") or "landing-odoo-key.txt"
    cutoff = datetime.now(UTC).replace(tzinfo=None, microsecond=0) - timedelta(seconds=2)
    with httpx.Client(
        base_url=origin, headers={"Authorization": f"Bearer {read_secret(key_file)}",
                                  "X-Odoo-Database": database},
        timeout=httpx.Timeout(15, connect=5), follow_redirects=False, trust_env=False,
    ) as client, psycopg.connect(
        host="127.0.0.1", port=int(os.environ.get("ENTERPRISEFLOW_LANDING_PORT", "55432")),
        dbname="enterpriseflow_landing", user="enterpriseflow_loader", connect_timeout=5,
        password=read_secret("landing-loader-password.txt"), autocommit=True,
    ) as conn:
        api = OdooAPI(client)
        landing = Landing(conn, f"{origin}|{database}")
        for model in ([args.model] if args.model else CONTRACTS):
            result = (verify_model(api, landing, model, cutoff, args.page_size) if args.mode == "verify"
                      else sync_model(api, landing, model, cutoff, args))
            print(json.dumps(result | {"mode": args.mode, "cutoff_utc": cutoff.isoformat()}, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, psycopg.Error) as error:
        LOG.error("Extraction stopped: %s", error)
        raise SystemExit(1) from None
