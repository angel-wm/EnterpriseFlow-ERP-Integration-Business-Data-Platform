"""Install the local read-only pilot identity from an Odoo shell."""

import base64
import json
from datetime import datetime, timedelta

from odoo import Command

contracts = json.loads(base64.b64decode(contracts_base64))
company = env.ref("base.main_company")
if env.cr.dbname != "enterpriseflow" or company.name != "Nexus Distribution":
    raise ValueError("Configure the extraction identity only on the synthetic ERP.")

group_name = "EnterpriseFlow landing reader"
group = env["res.groups"].search([("name", "=", group_name)], limit=1)
if not group:
    group = env["res.groups"].create({"name": group_name})

for name, contract in contracts.items():
    model = env["ir.model"]._get(name)
    fields = ["id", "write_date", *contract["fields"]]
    missing = set(fields).difference(env[name]._fields)
    if not model or missing:
        raise ValueError(f"Unknown fields on {name}: {sorted(missing)}")
    grant = env["ir.model.access"].search([("group_id", "=", group.id), ("model_id", "=", model.id)])
    if not grant:
        env["ir.model.access"].create({
            "name": f"EnterpriseFlow landing read {name}", "model_id": model.id, "group_id": group.id,
            "perm_read": True,
        })
    scope = contract["scope"]
    if scope != "global":
        domain = [("company_id", "=", company.id)]
        if scope == "shared":
            domain = ["|", ("company_id", "=", False), *domain]
        name = f"EnterpriseFlow landing scope {model.model}"
        rule = env["ir.rule"].search([("name", "=", name), ("model_id", "=", model.id)])
        values = {
            "name": name, "model_id": model.id, "groups": [Command.set(group.ids)],
            "domain_force": repr(domain), "perm_read": True, "perm_create": False,
            "perm_write": False, "perm_unlink": False,
        }
        if rule:
            rule.write(values)
        else:
            env["ir.rule"].create(values)

grants = env["ir.model.access"].search([("group_id", "=", group.id)])
if len(grants) != len(contracts) or set(grants.model_id.mapped("model")) != set(contracts) or any(
    not grant.perm_read or grant.perm_create or grant.perm_write or grant.perm_unlink
    for grant in grants
):
    raise ValueError("The landing group must have exactly the contract's read permissions.")

login = "enterpriseflow.landing.reader"
users = env["res.users"].with_context(no_reset_password=True)
user = users.search([("login", "=", login)], limit=1)
if not user:
    user = users.create({
        "name": group_name, "login": login, "group_ids": [Command.set(group.ids)],
        "company_id": company.id, "company_ids": [Command.set(company.ids)],
    })
if user.all_group_ids != group or user.company_ids != company:
    raise ValueError("Unexpected landing user permissions.")

keys = env["res.users.apikeys"].with_user(user).sudo()
name = "EnterpriseFlow landing JSON-2"
keys.search([("user_id", "=", user.id), ("name", "=", name)]).unlink()
token = keys._generate("rpc", name, datetime.now() + timedelta(days=7))
env.cr.commit()
# Shell commits do not publish the request-layer cache invalidation.
env.registry.clear_cache()
env.registry.signal_changes()
print(token)
