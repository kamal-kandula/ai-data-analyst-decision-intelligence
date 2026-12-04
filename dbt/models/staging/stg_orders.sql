select
    cast(order_id as varchar) as order_id,
    cast(revenue as double) as revenue,
    lower(region) as region,
    lower(channel) as channel,
    lower(product_category) as product_category,
    order_month
from {{ ref('orders') }}
