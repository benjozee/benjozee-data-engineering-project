{{ config(
    materialized='table'
) }}

WITH date_spine AS (

    SELECT
        generate_series(
            DATE '2026-01-01',
            DATE '2026-12-31',
            INTERVAL '1 day'
        )::date AS date_day

)

SELECT
    {{ dbt.hash('date_day') }} AS date_key,

    date_day,

    EXTRACT(YEAR FROM date_day)::INTEGER AS year,
    EXTRACT(QUARTER FROM date_day)::INTEGER AS quarter,
    EXTRACT(MONTH FROM date_day)::INTEGER AS month,
    TO_CHAR(date_day, 'Month') AS month_name,
    EXTRACT(DAY FROM date_day)::INTEGER AS day,

    EXTRACT(ISODOW FROM date_day)::INTEGER AS day_of_week,
    TO_CHAR(date_day, 'Day') AS day_name,

    CASE
        WHEN EXTRACT(ISODOW FROM date_day) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_spine