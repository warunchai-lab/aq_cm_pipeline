SELECT 
    observed_at,
    DATE(observed_at) AS observed_date,
    EXTRACT(HOUR FROM observed_at)::INT AS observed_hour,
    city,
    COALESCE(NULLIF(pm2_5, 'NaN'), 0)::NUMERIC(10,2) AS pm2_5_ugm3,
    COALESCE(NULLIF(pm10, 'NaN'), 0)::NUMERIC(10,2) AS pm10_ugm3,
    COALESCE(NULLIF(dust, 'NaN'), 0)::NUMERIC(10,2) AS dust_ugm3,
    COALESCE(NULLIF(carbon_dioxide, 'NaN'), 0)::NUMERIC(10,2) AS co2_ppm,
    COALESCE(NULLIF(carbon_monoxide, 'NaN'), 0)::NUMERIC(10,2) AS co_ugm3,
    COALESCE(NULLIF(nitrogen_dioxide, 'NaN'), 0)::NUMERIC(10,2) AS no2_ugm3,
    COALESCE(NULLIF(sulphur_dioxide, 'NaN'), 0)::NUMERIC(10,2) AS so2_ugm3,
    COALESCE(NULLIF(ozone, 'NaN'), 0)::NUMERIC(10,2) AS o3_ugm3,
    COALESCE(NULLIF(methane, 'NaN'), 0)::NUMERIC(10,2) AS ch4_ugm3,
    ingrested_at
FROM raw.cnx_air_quality
WHERE observed_at IS NOT NULL