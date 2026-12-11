{{ config(
    materialized='table'
) }}

SELECT
    {{ dbt.hash('customer_id') }} AS customer_key,

    customer_id,
    first_name,
    last_name,
    email,
    phone,
    signup_date,
    is_active,
    created_at,
    updated_at

FROM {{ ref('stg_customers') }}