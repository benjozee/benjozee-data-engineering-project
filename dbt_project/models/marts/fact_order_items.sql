{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='delete+insert'
) }}

SELECT
    {{ dbt.hash('oi.order_item_id') }} AS order_item_key,

    oi.order_item_id,
    oi.order_id,

    o.customer_id,
    oi.product_id,

    CAST(o.order_date AS DATE) AS order_date,

    oi.quantity,
    oi.unit_price,
    oi.discount_pct,

    (oi.quantity * oi.unit_price) AS gross_sales,

    (
        oi.quantity * oi.unit_price * oi.discount_pct / 100.0
    ) AS discount_amount,

    (
        oi.quantity * oi.unit_price *
        (1 - oi.discount_pct / 100.0)
    ) AS net_sales,

    o.status AS order_status,

    oi.created_at,
GREATEST(
    COALESCE(oi.updated_at, '1900-01-01'::timestamp),
    COALESCE(o.updated_at, '1900-01-01'::timestamp)
) AS updated_at

FROM {{ ref('stg_order_items') }} oi

INNER JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id


{% if is_incremental() %}

WHERE GREATEST(
    COALESCE(oi.updated_at, '1900-01-01'::timestamp),
    COALESCE(o.updated_at, '1900-01-01'::timestamp)
) >= (
    SELECT COALESCE(
        MAX(updated_at),
        '1900-01-01'::timestamp
    )
    FROM {{ this }}
)

{% endif %}