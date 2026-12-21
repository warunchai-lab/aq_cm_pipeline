SELECT DISTINCT
    observed_date AS date_key,
    EXTRACT(YEAR FROM observed_date)::INT AS year,
    EXTRACT(MONTH FROM observed_date)::INT AS month,
    TO_CHAR(observed_date, 'Day') AS day_name,
    EXTRACT(ISODOW FROM observed_date) IN (6, 7) AS is_weekend
FROM {{ ref('stg_air_quality') }}