select
    md5('customer-' || customer_id::text) as customer_key,
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    signup_date,
    is_active,
    created_at,
    updated_at
from {{ ref('stg_customers') }}