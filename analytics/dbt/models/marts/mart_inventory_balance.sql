with warehouse_movements as (
    select destination_warehouse_id as warehouse_id, product_id, units
    from {{ ref('fct_stock_movement') }}
    where destination_warehouse_id is not null

    union all

    select source_warehouse_id as warehouse_id, product_id, -units
    from {{ ref('fct_stock_movement') }}
    where source_warehouse_id is not null
)

select warehouse_id, product_id, sum(units) as on_hand_units
from warehouse_movements
group by warehouse_id, product_id
