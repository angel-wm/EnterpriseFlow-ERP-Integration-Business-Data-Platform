$ErrorActionPreference = 'Stop'
$secrets = Join-Path $PSScriptRoot '../infrastructure/secrets'
$erp = Join-Path $PSScriptRoot '../infrastructure/compose.yaml'
$landing = Join-Path $PSScriptRoot 'compose.yaml'
New-Item -ItemType Directory -Path $secrets -Force | Out-Null
foreach ($name in @('landing-admin-password.txt', 'landing-loader-password.txt')) {
    $path = Join-Path $secrets $name
    if (-not (Test-Path -LiteralPath $path)) {
        [IO.File]::WriteAllText($path, [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)))
    }
}

$contracts = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'contracts.json')))
$script = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'provision_odoo.py')
$key = ("contracts_base64 = '$contracts'`n" + $script) |
    docker compose -f $erp exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=error
if ($LASTEXITCODE -or $key -isnot [string] -or $key -cnotmatch '^[a-f0-9]{40}$') {
    throw 'Could not configure the Odoo landing credential.'
}
[IO.File]::WriteAllText((Join-Path $secrets 'landing-odoo-key.txt'), $key)
docker compose -f $landing up -d --wait
if ($LASTEXITCODE) {
    throw 'Could not start the landing service.'
}
