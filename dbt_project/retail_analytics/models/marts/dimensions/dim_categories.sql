select
    md5('category-' || category_id::text) as category_key,
    category_id,
    category_name,
    description,
    created_at,
    updated_at
from {{ ref('stg_categories') }}