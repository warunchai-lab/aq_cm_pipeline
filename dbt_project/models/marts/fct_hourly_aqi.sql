SELECT
    MD5(CAST(observed_at AS TEXT) || city) AS observation_id,
    observed_date AS date_key,
    observed_at,
    observed_hour,
    city,
    pm2_5_ugm3,
    pm10_ugm3,
    dust_ugm3,
    co2_ppm,
    co_ugm3,
    no2_ugm3,
    so2_ugm3,
    o3_ugm3,
    ch4_ugm3,
    CASE
        WHEN pm2_5_ugm3 <= 15.0 THEN 'Very Good (Blue)'
        WHEN pm2_5_ugm3 <= 25.0 THEN 'Good (Green)'
        WHEN pm2_5_ugm3 <= 37.5 THEN 'Moderate (Yellow)'
        WHEN pm2_5_ugm3 <= 75.0 THEN 'Unhealthy for Sensitive Groups (Orange)'
        ELSE 'Unhealthy (Red)'
    END AS air_quality_level
FROM {{ ref('stg_air_quality') }}