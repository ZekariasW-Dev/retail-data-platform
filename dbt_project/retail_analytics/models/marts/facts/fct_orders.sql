select
    o.order_id,
    c.customer_key,
    a.address_key,
    o.order_date,
    cast(o.order_date as date) as order_date_day,
    o.status as order_status,
    o.total_amount as order_total,
    o.created_at,
    o.updated_at
from {{ ref('stg_orders') }} as o
left join {{ ref('dim_customers') }} as c
    on o.customer_id = c.customer_id
left join {{ ref('dim_addresses') }} as a
    on o.shipping_address_id = a.address_id
