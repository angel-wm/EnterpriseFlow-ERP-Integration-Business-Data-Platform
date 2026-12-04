select
    lines.sale_line_id,
    lines.sale_order_id,
    orders.name as sale_order_number,
    orders.state,
    orders.customer_id,
    orders.currency_id,
    orders.warehouse_id,
    ((orders.ordered_at_utc at time zone 'UTC') at time zone 'America/Panama')::date as order_date,
    lines.product_id,
    lines.ordered_units,
    lines.delivered_units,
    lines.unit_price,
    lines.line_untaxed
from {{ ref('stg_odoo_sale_lines') }} as lines
left join {{ ref('stg_odoo_sale_orders') }} as orders using (sale_order_id)
