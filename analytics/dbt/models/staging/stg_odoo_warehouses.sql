select
    source_id as warehouse_id,
    {{ attr('name') }} as name,
    {{ attr('code') }} as warehouse_code,
    {{ attr('lot_stock_id', 'bigint') }} as stock_location_id,
    {{ attr('active', 'boolean') }} as active
from {{ ref('stg_odoo_records') }}
where model = 'stock.warehouse'
