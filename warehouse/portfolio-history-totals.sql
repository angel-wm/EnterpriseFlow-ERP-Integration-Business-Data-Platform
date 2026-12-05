with months as (
    select distinct date_trunc('month', calendar_date)::date as month
    from analytics.dim_date
), purchases as (
    select date_trunc('month', order_date)::date as month,
           count(distinct purchase_order_id) as purchase_orders,
           count(distinct supplier_id) as suppliers_with_orders,
           sum(ordered_units) as purchase_ordered_units,
           sum(received_units) as purchase_received_units
    from analytics.fct_purchase_line
    group by 1
), sales as (
    select date_trunc('month', order_date)::date as month,
           count(distinct sale_order_id) as sale_orders,
           count(distinct customer_id) as customers_with_orders,
           sum(ordered_units) as sale_ordered_units
    from analytics.fct_sales_line
    group by 1
), movements as (
    select date_trunc('month', movement_date)::date as month,
           count(distinct movement_date) as movement_days,
           count(distinct product_id) as products_with_activity,
           count(distinct picking_id) filter (
               where source_warehouse_id <> destination_warehouse_id and source_usage = 'internal' and destination_usage = 'internal'
           ) as transfers,
           count(distinct picking_id) filter (where source_usage = 'customer' and destination_usage = 'internal') as returns,
           sum(units) filter (where source_usage = 'supplier' and destination_usage = 'internal') as received_units,
           sum(units) filter (where source_usage = 'internal' and destination_usage = 'customer') as shipped_units,
           sum(case when source_usage = 'internal' and destination_usage = 'customer' then units
                    when source_usage = 'customer' and destination_usage = 'internal' then -units else 0 end) as net_delivered_units
    from analytics.fct_stock_movement
    group by 1
), finance as (
    select date_trunc('month', accounting_date)::date as month,
           count(*) filter (where document_type = 'in_invoice') as vendor_bills,
           count(*) filter (where document_type = 'out_invoice') as customer_invoices,
           count(*) filter (where document_type = 'out_refund') as credit_notes,
           round(100 * sum(signed_untaxed) filter (where counterparty_role = 'customer')) as sales_untaxed_cents,
           round(100 * sum(signed_untaxed) filter (where counterparty_role = 'vendor')) as vendor_untaxed_cents,
           round(100 * sum(signed_gross) filter (where counterparty_role = 'customer')) as sales_gross_cents,
           round(100 * sum(signed_gross) filter (where counterparty_role = 'vendor')) as vendor_gross_cents
    from analytics.fct_financial_document
    group by 1
), stock_delta as (
    select date_trunc('month', movement_date)::date as month, warehouse_id, sum(qty) as units
    from analytics.fct_stock_movement
    cross join lateral (values (source_warehouse_id, -units), (destination_warehouse_id, units)) as change(warehouse_id, qty)
    where warehouse_id is not null
    group by 1, 2
), stock_running as (
    select months.month, warehouse_code,
           sum(coalesce(units, 0)) over (partition by warehouse_id order by months.month) as balance
    from months cross join analytics.dim_warehouse
    left join stock_delta using (month, warehouse_id)
), stock as (
    select month, jsonb_object_agg(warehouse_code, balance) as ending_stock_by_warehouse
    from stock_running
    group by month
)
select row_to_json(result)
from (
    select to_char(month, 'YYYY-MM') as month,
           purchases.purchase_orders, purchases.suppliers_with_orders, purchases.purchase_ordered_units,
           purchases.purchase_received_units, sales.sale_orders, sales.customers_with_orders, sales.sale_ordered_units,
           movements.movement_days, movements.products_with_activity, movements.transfers, movements.returns,
           movements.received_units, movements.shipped_units, movements.net_delivered_units,
           finance.vendor_bills, finance.customer_invoices, finance.credit_notes, finance.sales_untaxed_cents,
           finance.vendor_untaxed_cents, finance.sales_gross_cents, finance.vendor_gross_cents,
           stock.ending_stock_by_warehouse
    from months
    left join purchases using (month)
    left join sales using (month)
    left join movements using (month)
    left join finance using (month)
    left join stock using (month)
    order by months.month
) as result;
