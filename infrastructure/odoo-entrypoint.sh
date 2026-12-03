#!/bin/bash
set -euo pipefail

master_password=$(cat /run/secrets/odoo_master_password)
if [[ ! "$master_password" =~ ^[[:xdigit:]]{64}$ ]]; then
    echo "The Odoo database master password must be a generated 64-character hex value." >&2
    exit 1
fi

export ODOO_RC
ODOO_RC=$(mktemp /tmp/enterpriseflow-odoo.XXXXXX)
cat /bootstrap/odoo.conf > "$ODOO_RC"
printf '\nadmin_passwd = %s\n' "$master_password" >> "$ODOO_RC"

if [[ "$1" == initialize ]]; then
    exec /bin/bash /bootstrap/init-odoo.sh
fi

exec /entrypoint.sh "$@"
