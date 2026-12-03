import logging
import time
from datetime import datetime

import httpx

LOG = logging.getLogger("enterpriseflow")
RETRYABLE = {408, 429, 500, 502, 503, 504}


class SourceError(RuntimeError):
    pass


def cursor_of(row):
    if type(row["id"]) is not int or row["id"] <= 0:
        raise SourceError("Invalid Odoo record ID.")
    return datetime.strptime(row["write_date"], "%Y-%m-%d %H:%M:%S"), row["id"]


def after_cursor(cursor):
    if cursor is None:
        return []
    date, row_id = cursor
    stamp = date.strftime("%Y-%m-%d %H:%M:%S")
    return ["|", ["write_date", ">", stamp], "&", ["write_date", "=", stamp], ["id", ">", row_id]]


class OdooAPI:
    def __init__(self, client, *, attempts=4, sleep=time.sleep):
        self.client = client
        self.attempts = attempts
        self.sleep = sleep

    def search(self, model, fields, domain, order, limit):
        values = {
            "fields": fields,
            "domain": domain,
            "order": order,
            "limit": limit,
            "context": {"active_test": False, "lang": "en_US"},
        }
        for attempt in range(self.attempts):
            response = None
            try:
                response = self.client.post(f"/json/2/{model}/search_read", json=values)
            except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError):
                pass
            if response is not None and response.status_code not in RETRYABLE:
                if response.status_code != 200:
                    raise SourceError(f"{model}: JSON-2 HTTP {response.status_code}.")
                try:
                    rows = response.json()
                except ValueError as error:
                    raise SourceError(f"{model}: invalid JSON response.") from error
                if not isinstance(rows, list) or len(rows) > limit or any(
                    not isinstance(row, dict) or not set(fields).issubset(row) for row in rows
                ):
                    raise SourceError(f"{model}: response differs from the field contract.")
                return [{field: relation_id(row[field]) for field in fields} for row in rows]
            if attempt + 1 < self.attempts:
                server_delay = response.headers.get("Retry-After", "") if response is not None else ""
                delay = min(int(server_delay), 30) if server_delay.isdecimal() else min(2 ** attempt, 8)
                LOG.warning("retry model=%s attempt=%s delay_seconds=%s", model, attempt + 1, delay)
                self.sleep(delay)
        raise SourceError(f"{model}: retry budget exhausted.")

    def pages(self, model, fields, cutoff, limit, cursor=None):
        upper = [["write_date", "<", cutoff.strftime("%Y-%m-%d %H:%M:%S")]]
        while True:
            rows = self.search(model, fields, upper + after_cursor(cursor), "write_date asc, id asc", limit)
            if not rows:
                return
            keys = [cursor_of(row) for row in rows]
            if keys != sorted(set(keys)) or (cursor is not None and keys[0] <= cursor) or keys[-1][0] >= cutoff:
                raise SourceError(f"{model}: source page is outside the expected keyset.")
            cursor = keys[-1]
            yield rows, cursor
            if len(rows) < limit:
                return

    def inventory(self, model, limit):
        after = 0
        while True:
            rows = self.search(model, ["id"], [["id", ">", after]], "id asc", limit)
            ids = [row["id"] for row in rows]
            if not ids:
                return
            if any(type(row_id) is not int for row_id in ids) or ids != sorted(set(ids)) or ids[0] <= after:
                raise SourceError(f"{model}: invalid ID inventory.")
            yield from ids
            after = ids[-1]
            if len(ids) < limit:
                return


def relation_id(value):
    """Keep relational identifiers stable when an Odoo display name changes."""
    if isinstance(value, list) and len(value) == 2 and type(value[0]) is int and isinstance(value[1], str):
        return value[0]
    return value
