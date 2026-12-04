with dates as (
    select order_date as day from {{ ref('fct_purchase_line') }}
    union all select order_date from {{ ref('fct_sales_line') }}
    union all select movement_date from {{ ref('fct_stock_movement') }}
    union all select accounting_date from {{ ref('fct_financial_document') }}
), bounds as (
    select min(day) as first_day, max(day) as last_day
    from dates
)

select
    series.day::date as calendar_date,
    extract(year from series.day)::integer as calendar_year,
    extract(month from series.day)::integer as calendar_month
from bounds
cross join lateral generate_series(first_day::timestamp, last_day::timestamp, interval '1 day') as series(day)
