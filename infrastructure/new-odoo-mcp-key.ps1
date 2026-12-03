$ErrorActionPreference = 'Stop'
$compose = Join-Path $PSScriptRoot 'compose.yaml'
$keyFile = Join-Path $PSScriptRoot 'secrets/odoo-mcp-key.txt'
$apiKey = @'
from datetime import datetime, timedelta

user = env["res.users"].search([("login", "=", "enterpriseflow.integration.reader")], limit=1)
assert user and user.all_group_ids.mapped("name") == ["EnterpriseFlow integration reader"]
keys = env["res.users.apikeys"].with_user(user).sudo()
name = "EnterpriseFlow local Codex MCP"
keys.search([("user_id", "=", user.id), ("name", "=", name)]).unlink()
print(keys._generate("rpc", name, datetime.now() + timedelta(days=7)))
env.cr.commit()
'@ | docker compose -f $compose exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=error

if ($LASTEXITCODE -or $apiKey -isnot [string] -or $apiKey -cnotmatch '^[a-f0-9]{40}$') {
    throw 'Could not issue the local Odoo MCP key. Run the JSON-2 check first.'
}
[System.IO.File]::WriteAllText($keyFile, $apiKey)
Write-Output 'Stored the seven-day Odoo MCP key in the local ignored secrets directory.'
