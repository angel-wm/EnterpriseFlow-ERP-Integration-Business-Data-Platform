select
    source_id as sale_line_id,
    {{ attr('order_id', 'bigint') }} as sale_order_id,
    {{ attr('product_id', 'bigint') }} as product_id,
    {{ attr('product_uom_qty', 'numeric') }} as ordered_units,
    {{ attr('qty_delivered', 'numeric') }} as delivered_units,
    {{ attr('price_unit', 'numeric') }} as unit_price,
    {{ attr('price_subtotal', 'numeric') }} as line_untaxed
from {{ ref('stg_odoo_records') }}
where model = 'sale.order.line'
