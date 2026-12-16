{{
    config(
        materialized='incremental',
        unique_key='order_item_id',
        incremental_strategy='delete+insert'
    )
}}
with order_items as (
    select *
    from {{ ref('stg_order_items') }}
    {% if is_incremental() %}
        where updated_at >= (
            select coalesce(
                max(updated_at),
                '1900-01-01'::timestamp
            )
            from {{ this }}
        )
    {% endif %}
),
orders as (
    select *
    from {{ ref('stg_orders') }}
),
calculated as (
    select
        oi.order_item_id,
        oi.order_id,
        o.customer_id,
        o.order_date,
        o.status as order_status,
        oi.product_id,
        oi.quantity,
        oi.unit_price,
        oi.discount_pct,
        oi.quantity * oi.unit_price as gross_line_amount,
        oi.created_at,
        oi.updated_at
    from order_items as oi
    inner join orders as o
        on oi.order_id = o.order_id
)
select
    ci.order_item_id,
    ci.order_id,
    c.customer_key,
    p.product_key,
    p.category_key,
    ci.order_date,
    ci.order_status,
    ci.quantity,
    ci.unit_price,
    ci.discount_pct,
    ci.gross_line_amount,
    ci.created_at,
    ci.updated_at
from calculated as ci
left join {{ ref('dim_customers') }} as c
    on ci.customer_id = c.customer_id
left join {{ ref('dim_products') }} as p
    on ci.product_id = p.product_id