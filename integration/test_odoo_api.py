import json
from datetime import datetime

import httpx
import pytest

from odoo_api import OdooAPI, SourceError


def test_keyset_preserves_records_with_identical_write_dates():
    stamp = "2026-12-03 15:30:00"
    rows = [{"id": i, "write_date": stamp, "partner_id": [7, "Synthetic partner"]} for i in (1, 4, 9)]
    queries = []

    def handler(request):
        query = json.loads(request.content)
        queries.append(query)
        assert query["order"] == "write_date asc, id asc"
        assert query["context"]["active_test"] is False
        after = query["domain"][-1][-1] if len(query["domain"]) > 1 else 0
        return httpx.Response(200, json=[row for row in rows if row["id"] > after][:query["limit"]])

    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(handler)) as client:
        pages = list(OdooAPI(client).pages(
            "sale.order", ["id", "write_date", "partner_id"], datetime(2026, 12, 3, 15, 31), 2,
        ))
    assert [row["id"] for page, _ in pages for row in page] == [1, 4, 9]
    assert all(row["partner_id"] == 7 for page, _ in pages for row in page)
    assert queries[1]["domain"] == [
        ["write_date", "<", "2026-12-03 15:31:00"],
        "|", ["write_date", ">", stamp], "&", ["write_date", "=", stamp], ["id", ">", 4],
    ]


def test_retry_timeout_and_rate_limit_then_read():
    calls = []
    sleeps = []

    def handler(request):
        calls.append(request)
        if len(calls) == 1:
            raise httpx.ReadTimeout("synthetic", request=request)
        if len(calls) == 2:
            return httpx.Response(429, headers={"Retry-After": "3"})
        return httpx.Response(200, json=[{"id": 1}])

    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(handler)) as client:
        api = OdooAPI(client, sleep=sleeps.append)
        assert api.search("res.partner", ["id"], [], "id asc", 10) == [{"id": 1}]
    assert len(calls) == 3
    assert sleeps == [1, 3]


@pytest.mark.parametrize("status", [400, 401, 403, 404])
def test_permanent_errors_are_not_retried(status):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(status, json={"message": "detail deliberately excluded"})

    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(SourceError, match=f"HTTP {status}"):
            OdooAPI(client).search("res.partner", ["id"], [], "id asc", 10)
    assert len(calls) == 1


def test_bad_response_contract_is_rejected():
    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(
        lambda request: httpx.Response(200, json=[{"id": 1}]),
    )) as client:
        with pytest.raises(SourceError, match="field contract"):
            OdooAPI(client).search("res.partner", ["id", "write_date"], [], "id asc", 10)


def test_keyset_rejects_nonadvancing_pages():
    row = {"id": 1, "write_date": "2026-12-03 15:30:00"}
    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(
        lambda request: httpx.Response(200, json=[row]),
    )) as client:
        with pytest.raises(SourceError, match="keyset"):
            list(OdooAPI(client).pages("res.partner", ["id", "write_date"], datetime(2026, 12, 3, 15, 31), 1))
