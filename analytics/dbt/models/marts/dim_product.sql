with variants as (
    select source_id as product_id, {{ attr('product_tmpl_id', 'bigint') }} as template_id,
        {{ attr('default_code') }} as sku, {{ attr('active', 'boolean') }} as active
    from {{ ref('stg_odoo_records') }}
    where model = 'product.product'
), templates as (
    select source_id as template_id, {{ attr('name') }} as product_name,
        {{ attr('categ_id', 'bigint') }} as category_id, {{ attr('uom_id', 'bigint') }} as uom_id
    from {{ ref('stg_odoo_records') }}
    where model = 'product.template'
), categories as (
    select source_id as category_id, {{ attr('name') }} as category_name
    from {{ ref('stg_odoo_records') }}
    where model = 'product.category'
), units as (
    select source_id as uom_id, {{ attr('name') }} as unit_name
    from {{ ref('stg_odoo_records') }}
    where model = 'uom.uom'
)

select
    variants.product_id, variants.template_id, variants.sku, variants.active,
    templates.product_name, categories.category_name, units.unit_name
from variants
left join templates using (template_id)
left join categories using (category_id)
left join units using (uom_id)
