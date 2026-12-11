{{ config(
    materialized='table'
) }}

SELECT
    {{ dbt.hash('p.product_id') }} AS product_key,

    p.product_id,
    p.category_id,

    p.sku,
    p.product_name,

    c.category_name,
    c.description AS category_description,

    p.unit_price,
    p.cost_price,

    (p.unit_price - p.cost_price) AS profit_margin,

    p.is_active,

    p.created_at,
    p.updated_at

FROM {{ ref('stg_products') }} p

LEFT JOIN {{ ref('stg_categories') }} c
    ON p.category_id = c.category_id