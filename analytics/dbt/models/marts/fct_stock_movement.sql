select
    movements.stock_move_id,
    movements.product_id,
    movements.picking_id,
    pickings.name as picking_number,
    movements.returned_move_id,
    movements.source_location_id,
    movements.destination_location_id,
    source_location.usage as source_usage,
    destination_location.usage as destination_usage,
    source_location.warehouse_id as source_warehouse_id,
    destination_location.warehouse_id as destination_warehouse_id,
    ((coalesce(pickings.done_at_utc, movements.move_at_utc) at time zone 'UTC')
        at time zone 'America/Panama')::date as movement_date,
    movements.units
from {{ ref('stg_odoo_stock_moves') }} as movements
left join {{ ref('stg_odoo_pickings') }} as pickings using (picking_id)
left join {{ ref('dim_location') }} as source_location on movements.source_location_id = source_location.location_id
left join {{ ref('dim_location') }} as destination_location
    on movements.destination_location_id = destination_location.location_id
where movements.state = 'done'
