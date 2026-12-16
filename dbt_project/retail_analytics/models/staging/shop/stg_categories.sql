
with source as (

    select *
    from {{ source('shop', 'categories') }}

),

renamed as (

    select
        category_id,
        trim(category_name) as category_name,
        description,
        created_at,
        updated_at

    from source

)

select *
from renamed
