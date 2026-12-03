"""Verify the local JSON-2 permissions from an Odoo shell."""

import json
from datetime import datetime, timedelta
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from odoo import Command

country_model = env["ir.model"]._get("res.country")
groups = env["res.groups"]
group_name = "EnterpriseFlow integration reader"
group = groups.search([("name", "=", group_name)], limit=1)
if not group:
    group = groups.create({"name": group_name})

access = env["ir.model.access"]
grants = access.search([("group_id", "=", group.id)])
if not grants:
    access.create(
        {
            "name": "EnterpriseFlow country read",
            "group_id": group.id,
            "model_id": country_model.id,
            "perm_read": True,
        }
    )
else:
    assert len(grants) == 1 and grants.model_id == country_model
    assert grants.perm_read and not (grants.perm_write or grants.perm_create or grants.perm_unlink)

users = env["res.users"].with_context(no_reset_password=True)
login = "enterpriseflow.integration.reader"
user = users.search([("login", "=", login)], limit=1)
if not user:
    user = users.create(
        {
            "name": group_name,
            "login": login,
            "group_ids": [Command.set(group.ids)],
        }
    )
assert user.all_group_ids == group

name = f"EnterpriseFlow JSON-2 smoke {uuid4().hex}"
keys = env["res.users.apikeys"].with_user(user).sudo()
token = keys._generate("rpc", name, datetime.now() + timedelta(minutes=10))
env.cr.commit()


def request(method, payload, headers):
    target = f"http://127.0.0.1:8069/json/2/{method}"
    req = Request(target, data=json.dumps(payload).encode(), headers=headers)
    try:
        with urlopen(req, timeout=15) as result:
            return result.status, json.load(result)
    except HTTPError as error:
        return error.code, None


try:
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    status, countries = request("res.country/search_read", {"domain": [["code", "=", "PA"]], "fields": ["code"]}, headers)
    assert status == 200 and len(countries) == 1 and countries[0]["code"] == "PA", status
    denied, _ = request("res.users/search_read", {"domain": [], "limit": 1}, headers)
    assert denied == 403, denied
    anonymous, _ = request("res.country/search_read", {"limit": 1}, {"Content-Type": "application/json"})
    assert anonymous == 401, anonymous
    print("JSON-2 passed: country read 200, users read denied 403, missing key denied 401.")
finally:
    keys.search([("user_id", "=", user.id), ("name", "=", name)]).unlink()
    env.cr.commit()
