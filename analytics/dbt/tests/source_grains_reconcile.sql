with source_counts as (
    select
        (select count(*) from {{ ref('stg_odoo_purchase_lines') }}) as purchases,
        (select count(*) from {{ ref('stg_odoo_sale_lines') }}) as sales,
        (select count(*) from {{ ref('stg_odoo_stock_moves') }} where state = 'done') as moves,
        (select count(*) from {{ ref('int_posted_documents') }}) as documents
)

select *
from source_counts
where purchases <> (select count(*) from {{ ref('fct_purchase_line') }})
    or sales <> (select count(*) from {{ ref('fct_sales_line') }})
    or moves <> (select count(*) from {{ ref('fct_stock_movement') }})
    or documents <> (select count(*) from {{ ref('fct_financial_document') }})
