select
    model,
    source_id,
    source_write_date as source_write_date_utc,
    payload
from {{ source('odoo', 'odoo_record') }}
where missing_at is null
    and source = '{{ var("odoo_source", "http://127.0.0.1:8069|enterpriseflow") | replace("'", "''") }}'
