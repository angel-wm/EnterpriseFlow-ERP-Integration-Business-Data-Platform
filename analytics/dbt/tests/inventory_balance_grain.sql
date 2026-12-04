select warehouse_id, product_id
from {{ ref('mart_inventory_balance') }}
group by warehouse_id, product_id
having count(*) > 1
