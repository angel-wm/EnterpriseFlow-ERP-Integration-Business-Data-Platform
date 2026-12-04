select
    lines.purchase_line_id,
    lines.purchase_order_id,
    orders.name as purchase_order_number,
    orders.state,
    orders.supplier_id,
    orders.currency_id,
    ((orders.ordered_at_utc at time zone 'UTC') at time zone 'America/Panama')::date as order_date,
    lines.product_id,
    lines.ordered_units,
    lines.received_units,
    lines.unit_price,
    lines.line_untaxed
from {{ ref('stg_odoo_purchase_lines') }} as lines
left join {{ ref('stg_odoo_purchase_orders') }} as orders using (purchase_order_id)
