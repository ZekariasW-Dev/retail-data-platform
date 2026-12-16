select
    md5('product-' || p.product_id::text) as product_key,
    p.product_id,
    c.category_key,
    p.category_id,
    c.category_name,
    p.sku,
    p.product_name,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.created_at,
    p.updated_at
from {{ ref('stg_products') }} as p
left join {{ ref('dim_categories') }} as c
    on p.category_id = c.category_id