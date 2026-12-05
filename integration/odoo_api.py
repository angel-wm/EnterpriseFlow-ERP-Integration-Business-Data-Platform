import logging
import time
from datetime import datetime, timedelta

import httpx

LOG = logging.getLogger("enterpriseflow")
RETRYABLE = {408, 429, 500, 502, 503, 504}


class SourceError(RuntimeError):
    pass


def cursor_of(row):
    if type(row["id"]) is not int or row["id"] <= 0:
        raise SourceError("Invalid Odoo record ID.")
    return datetime.strptime(row["write_date"], "%Y-%m-%d %H:%M:%S"), row["id"]


def stamp(value):
    return value.strftime("%Y-%m-%d %H:%M:%S")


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
        second = timedelta(seconds=1)
        upper = [["write_date", "<", stamp(cutoff)]]
        lower = []
        if cursor is not None:
            cursor_second, row_id = cursor
            if cursor_second >= cutoff:
                return
            yield from self.second_pages(model, fields, cursor_second, limit, row_id)
            lower = [["write_date", ">=", stamp(cursor_second + second)]]
        while True:
            rows = self.search(model, fields, upper + lower, "write_date asc, id asc", limit)
            if not rows:
                return
            keys = [cursor_of(row) for row in rows]
            seconds = [date for date, _ in keys]
            if (seconds != sorted(seconds) or len(set(keys)) != len(keys) or seconds[-1] >= cutoff
                    or (lower and stamp(seconds[0]) < lower[0][2])):
                raise SourceError(f"{model}: source page is outside the expected keyset.")
            if len(rows) < limit:
                ordered = sorted(rows, key=cursor_of)
                yield ordered, cursor_of(ordered[-1])
                return
            # Odoo orders by the full timestamp but JSON-2 serializes it to whole seconds.
            boundary = seconds[-1]
            complete = sorted((row for row in rows if cursor_of(row)[0] < boundary), key=cursor_of)
            if complete:
                yield complete, cursor_of(complete[-1])
            yield from self.second_pages(model, fields, boundary, limit)
            lower = [["write_date", ">=", stamp(boundary + second)]]

    def second_pages(self, model, fields, boundary, limit, after=0):
        window = [["write_date", ">=", stamp(boundary)],
                  ["write_date", "<", stamp(boundary + timedelta(seconds=1))]]
        for rows in self.id_pages(model, fields, window, limit, after):
            if any(cursor_of(row)[0] != boundary for row in rows):
                raise SourceError(f"{model}: source page is outside the expected keyset second.")
            yield rows, cursor_of(rows[-1])

    def id_pages(self, model, fields, domain, limit, after=0):
        while True:
            rows = self.search(model, fields, domain + [["id", ">", after]], "id asc", limit)
            ids = [row["id"] for row in rows]
            if ids != sorted(set(ids)) or (ids and ids[0] <= after):
                raise SourceError(f"{model}: source ID keyset did not advance.")
            if rows:
                yield rows
                after = ids[-1]
            if len(rows) < limit:
                return

    def snapshot(self, model, fields, cutoff, limit):
        return self.id_pages(model, fields, [["write_date", "<", stamp(cutoff)]], limit)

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
