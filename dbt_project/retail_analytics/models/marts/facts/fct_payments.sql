select
    p.payment_id,
    p.order_id,
    c.customer_key,
    p.payment_method,
    pm.payment_group,
    p.payment_status,
    p.amount as payment_amount,
    p.transaction_ref,
    p.paid_at,
    p.created_at,
    p.updated_at
from {{ ref('stg_payments') }} as p
left join {{ ref('payment_method_groups') }} as pm
    on p.payment_method = pm.payment_method
left join {{ ref('stg_orders') }} as o
    on p.order_id = o.order_id
left join {{ ref('dim_customers') }} as c
    on o.customer_id = c.customer_id