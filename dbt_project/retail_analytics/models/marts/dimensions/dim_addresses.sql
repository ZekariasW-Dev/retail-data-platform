select
    md5('address-' || a.address_id::text) as address_key,
    a.address_id,
    c.customer_key,
    a.customer_id,
    a.address_type,
    a.address_line,
    a.city,
    a.state,
    a.country,
    a.postal_code,
    a.is_default,
    a.created_at,
    a.updated_at
from {{ ref('stg_addresses') }} as a
left join {{ ref('dim_customers') }} as c
    on a.customer_id = c.customer_id