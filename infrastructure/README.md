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

## Configure the pilot company

Run this sequence after initial setup and before entering business transactions. It sets the Panama company before installing the localization and reapplies USD after installation. Finish each step successfully before continuing.

```powershell
$compose = 'infrastructure/compose.yaml'
docker compose -f $compose stop odoo
Get-Content infrastructure/configure-company.py -Raw |
    docker compose -f $compose run --rm -T odoo odoo shell --database=enterpriseflow --no-http
docker compose -f $compose run --rm -T odoo odoo --database=enterpriseflow --init=crm,sale_management,sale_stock,purchase_stock,l10n_pa --without-demo=True --no-http --stop-after-init
Get-Content infrastructure/configure-company.py -Raw |
    docker compose -f $compose run --rm -T odoo odoo shell --database=enterpriseflow --no-http
docker compose -f $compose up -d --wait odoo
```

## Enable Codex inspection

Use the ERP check to provision the dedicated user and verify permissions. Then issue the seven-day key for the project launcher.

```powershell
Get-Content infrastructure/check-json2.py -Raw |
    docker compose -f infrastructure/compose.yaml exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=warn
pwsh -NoProfile -File infrastructure/new-odoo-mcp-key.ps1
```

Open a new Codex Desktop session in the trusted EnterpriseFlow workspace. The [project configuration](../.codex/config.toml) allows `search_records` and `get_record`. The initial integration identity can read country records. The key stays in the ignored secrets directory. Run the key script again to rotate it when it expires.

## Back up and verify recovery

1. Stop the Odoo service while capturing the database and filestore. From the running `db` service, run `pg_dump -U postgres -Fc --no-owner --no-privileges -f /tmp/enterpriseflow.dump enterpriseflow`, then copy the archive out with `docker compose cp`.
2. In a one-off Odoo container with the same named volume, archive `/var/lib/odoo/filestore/enterpriseflow` with `tar`. Keep the archive and database dump together under the ignored `infrastructure/backups/` directory. Start the source Odoo service again.
3. Select an unused Compose project name with `-p` and start its database service using fresh volumes. Copy the dump into its database container and run `pg_restore -U postgres --role=odoo --no-owner --no-privileges --exit-on-error --dbname=enterpriseflow /tmp/enterpriseflow.dump`.
4. In a one-off Odoo container in the restore project, extract the matching filestore into `/var/lib/odoo/filestore`. Use the Odoo shell in that project to verify the company and open a known attachment before accepting recovery.
