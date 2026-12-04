{% if var('validate_pilot', false) %}
with product as (
    select product_id from {{ ref('dim_product') }} where sku = 'NX-NET-001'
), stock as (
    select
        sum(balance.on_hand_units) filter (where warehouse.warehouse_code = 'WH') as wh_units,
        sum(balance.on_hand_units) filter (where warehouse.warehouse_code = 'NX2') as nx2_units
    from {{ ref('mart_inventory_balance') }} as balance
    join {{ ref('dim_warehouse') }} as warehouse using (warehouse_id)
    join product using (product_id)
), movement as (
    select
        sum(units) filter (where source_usage = 'supplier' and destination_usage = 'internal') as receipts,
        sum(case when destination_usage = 'customer' then units
                 when source_usage = 'customer' then -units else 0 end) as delivered_net
    from {{ ref('fct_stock_movement') }}
    join product using (product_id)
), financials as (
    select
        sum(signed_gross) filter (where counterparty_role = 'vendor' and currency_code = 'USD') as vendor_total,
        sum(signed_untaxed) filter (where counterparty_role = 'customer' and currency_code = 'USD') as customer_untaxed,
        sum(signed_tax) filter (where counterparty_role = 'customer' and currency_code = 'USD') as customer_tax,
        sum(signed_gross) filter (where counterparty_role = 'customer' and currency_code = 'USD') as customer_total,
        sum(signed_gross) filter (where counterparty_role = 'customer' and currency_code = 'PAB') as pab_offset
    from {{ ref('fct_financial_document') }}
    join {{ ref('dim_currency') }} using (currency_id)
)

select *
from stock cross join movement cross join financials
where wh_units is distinct from 6 or nx2_units is distinct from 2
    or receipts is distinct from 10 or delivered_net is distinct from 2
    or vendor_total is distinct from 955.62 or customer_untaxed is distinct from 240.00
    or customer_tax is distinct from 16.80 or customer_total is distinct from 256.80
    or coalesce(pab_offset, 0) <> 0
{% else %}
select 1 as pilot_validation_disabled where false
{% endif %}
