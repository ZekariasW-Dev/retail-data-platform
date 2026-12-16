
with source as (

    select *
    from {{ source('shop', 'customers') }}

),

renamed as (

    select
        customer_id,
        first_name,
        last_name,
        lower(trim(email)) as email,
        phone,
        signup_date,
        is_active,
        created_at,
        updated_at

    from source

)

select *
from renamed
