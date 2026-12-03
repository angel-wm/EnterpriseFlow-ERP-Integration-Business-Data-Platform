#!/bin/bash
set -euo pipefail

if [[ ! -s /run/secrets/odoo_admin_password ]]; then
    echo "Set the Odoo administrator password before setup." >&2
    exit 1
fi

database_state=$(python3 - <<'PY'
import os
from pathlib import Path

import psycopg2

with psycopg2.connect(
    dbname="enterpriseflow",
    host=os.environ["HOST"],
    user=os.environ["USER"],
    password=Path(os.environ["PASSWORD_FILE"]).read_text().strip(),
) as connection, connection.cursor() as cursor:
    cursor.execute("SELECT to_regclass('public.ir_module_module')")
    print("initialized" if cursor.fetchone()[0] else "empty")
PY
)

if [[ "$database_state" == empty ]]; then
    /entrypoint.sh odoo --database=enterpriseflow --init=base --without-demo=True --no-http --stop-after-init
fi

/entrypoint.sh odoo shell --database=enterpriseflow --no-http <<'PY'
from pathlib import Path

password = Path("/run/secrets/odoo_admin_password").read_text().strip()
if not password:
    raise ValueError("Set a nonempty Odoo administrator password.")
env.ref("base.user_admin").write({"password": password})
env.cr.commit()
PY
