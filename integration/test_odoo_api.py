import json
from datetime import datetime

import httpx
import pytest

from odoo_api import OdooAPI, SourceError


def test_keyset_preserves_same_second_records_sorted_differently_by_odoo():
    boundary = datetime(2026, 12, 3, 15, 30)
    cutoff = datetime(2026, 12, 3, 15, 31)
    stamps = {9: boundary, 4: boundary.replace(microsecond=200), 1: boundary.replace(microsecond=400),
              25: boundary.replace(second=1), 31: cutoff}

    def handler(request):
        query = json.loads(request.content)
        assert query["context"]["active_test"] is False
        remaining = list(stamps)
        for field, operator, value in query["domain"]:
            if field == "id":
                remaining = [record for record in remaining if record > value]
            elif operator == ">=":
                remaining = [record for record in remaining if stamps[record] >= datetime.fromisoformat(value)]
            else:
                assert operator == "<"
                remaining = [record for record in remaining if stamps[record] < datetime.fromisoformat(value)]
        if query["order"] == "id asc":
            remaining.sort()
        else:
            assert query["order"] == "write_date asc, id asc"
            remaining.sort(key=lambda record: (stamps[record], record))
        return httpx.Response(200, json=[{
            "id": record, "write_date": stamps[record].strftime("%Y-%m-%d %H:%M:%S"),
            "partner_id": [7, "Synthetic partner"],
        } for record in remaining[:query["limit"]]])

    with httpx.Client(base_url="http://localhost", transport=httpx.MockTransport(handler)) as client:
        api = OdooAPI(client)
        fields = ["id", "write_date", "partner_id"]
        pages = list(api.pages("sale.order", fields, cutoff, 2))
        resumed = list(api.pages("sale.order", fields, cutoff, 2, cursor=(boundary, 4)))
        snapshot = list(api.snapshot("sale.order", fields, cutoff, 2))
    assert [row["id"] for page, _ in pages for row in page] == [1, 4, 9, 25]
    assert [row["id"] for page, _ in resumed for row in page] == [9, 25]
    assert [row["id"] for page in snapshot for row in page] == [1, 4, 9, 25]
    assert all(row["partner_id"] == 7 for page, _ in pages for row in page)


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
