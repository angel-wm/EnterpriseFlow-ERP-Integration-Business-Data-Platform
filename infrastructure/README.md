# Local ERP setup

EnterpriseFlow uses Docker Desktop in Linux-container mode. The Compose stack pins Odoo 19.0 and PostgreSQL 18.7 by digest. PostgreSQL stays on an internal network. Odoo publishes only `127.0.0.1:8069` and uses a dedicated PostgreSQL role without superuser, database creation or role administration privileges.

## Start from a fresh checkout

From the repository root, generate the four local secrets. The script preserves existing files.

```powershell
$secretPath = Join-Path (Get-Location).Path 'infrastructure/secrets'
New-Item -ItemType Directory -Path $secretPath -Force | Out-Null
$secretNames = @(
    'postgres-admin-password.txt',
    'odoo-db-password.txt',
    'odoo-admin-password.txt',
    'odoo-master-password.txt'
)
foreach ($name in $secretNames) {
    $filePath = Join-Path $secretPath $name
    if (-not (Test-Path -LiteralPath $filePath)) {
        $bytes = [Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
        [System.IO.File]::WriteAllText($filePath, [Convert]::ToHexString($bytes))
    }
}
```

Run each command after the previous one succeeds.

```powershell
docker compose -f infrastructure/compose.yaml --profile setup config --quiet
docker compose -f infrastructure/compose.yaml up -d --wait db
docker compose -f infrastructure/compose.yaml run --rm odoo-init
docker compose -f infrastructure/compose.yaml up -d --wait odoo
docker compose -f infrastructure/compose.yaml ps
```

Open [Odoo on localhost](http://127.0.0.1:8069/web/login). Sign in as `admin` with the value stored in `infrastructure/secrets/odoo-admin-password.txt`. The setup job initializes the database with Odoo demo data disabled and reapplies the local administrator password on subsequent runs. A normal restart uses `docker compose -f infrastructure/compose.yaml up -d --wait`.

Change `ENTERPRISEFLOW_ODOO_PORT` in your PowerShell environment before startup if port 8069 is occupied. Stop the stack with `docker compose -f infrastructure/compose.yaml stop`. Both the database and the Odoo filestore use named volumes.
