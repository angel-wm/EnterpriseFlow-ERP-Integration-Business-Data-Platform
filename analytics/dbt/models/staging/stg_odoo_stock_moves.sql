select
    source_id as stock_move_id,
    {{ attr('picking_id', 'bigint') }} as picking_id,
    {{ attr('product_id', 'bigint') }} as product_id,
    {{ attr('location_id', 'bigint') }} as source_location_id,
    {{ attr('location_dest_id', 'bigint') }} as destination_location_id,
    {{ attr('origin_returned_move_id', 'bigint') }} as returned_move_id,
    {{ attr('state') }} as state,
    {{ attr('date', 'timestamp') }} as move_at_utc,
    {{ attr('quantity', 'numeric') }} as units
from {{ ref('stg_odoo_records') }}
where model = 'stock.move'
