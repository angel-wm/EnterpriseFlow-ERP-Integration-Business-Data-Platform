select
    source_id as purchase_line_id,
    {{ attr('order_id', 'bigint') }} as purchase_order_id,
    {{ attr('product_id', 'bigint') }} as product_id,
    {{ attr('product_qty', 'numeric') }} as ordered_units,
    {{ attr('qty_received', 'numeric') }} as received_units,
    {{ attr('price_unit', 'numeric') }} as unit_price,
    {{ attr('price_subtotal', 'numeric') }} as line_untaxed
from {{ ref('stg_odoo_records') }}
where model = 'purchase.order.line'
