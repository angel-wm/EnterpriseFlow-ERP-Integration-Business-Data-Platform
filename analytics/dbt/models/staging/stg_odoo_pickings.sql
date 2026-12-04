select
    source_id as picking_id,
    {{ attr('name') }} as name,
    {{ attr('date_done', 'timestamp') }} as done_at_utc,
    {{ attr('backorder_id', 'bigint') }} as backorder_id,
    {{ attr('return_id', 'bigint') }} as return_picking_id
from {{ ref('stg_odoo_records') }}
where model = 'stock.picking'
