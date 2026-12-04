select
    region,
    sum(revenue) as total_revenue,
    count(distinct order_id) as order_count,
    avg(revenue) as average_order_value
from {{ ref('stg_orders') }}
group by region
