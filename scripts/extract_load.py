import openmeteo_requests
import os
import pandas as pd
import requests_cache
from retry_requests import retry

#Modify from https://open-meteo.com/en/docs/air-quality-api

def fetch_openmeteo_aqi(past_days: int = 7) -> pd.DataFrame: # มาตราฐาน 7 วันย้อนหลัง
    # Setup the Open-Meteo API client with cache and retry on error
    cache_dir = os.path.join(os.getenv("TEMP", "/tmp"), "openmeteo_cache") # เก็บใน %Temp% แทน
    cache_session = requests_cache.CachedSession(cache_dir, expire_after = 3600) # 3600 วินาที
    retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2) # 5 ครั้ง ครั้งละ 0.2 * (2 ^ จำนวนครั้ง)
    openmeteo = openmeteo_requests.Client(session = retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    
    hourly_vars = ["pm10", "pm2_5", "dust", "carbon_dioxide", "carbon_monoxide",
            "nitrogen_dioxide", "sulphur_dioxide", "ozone", "methane"]
    
    params = {
        "latitude": 18.7904,
        "longitude": 98.9847, #Chiang Mai
        "hourly": hourly_vars,
        "timezone": "Asia/Bangkok",
        "past_days": past_days,
        "forecast_days": 1, #ปัจจุบันจะเก็บในส่วนนี้
    }
    responses = openmeteo.weather_api(url, params = params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]

    # Process hourly data. The order of variables needs to be the same as requested.
    hourly = response.Hourly()
    hourly_pm10 = hourly.Variables(0).ValuesAsNumpy()
    hourly_pm2_5 = hourly.Variables(1).ValuesAsNumpy()
    hourly_dust = hourly.Variables(2).ValuesAsNumpy()
    hourly_carbon_dioxide = hourly.Variables(3).ValuesAsNumpy()
    hourly_carbon_monoxide = hourly.Variables(4).ValuesAsNumpy()
    hourly_nitrogen_dioxide = hourly.Variables(5).ValuesAsNumpy()
    hourly_sulphur_dioxide = hourly.Variables(6).ValuesAsNumpy()
    hourly_ozone = hourly.Variables(7).ValuesAsNumpy()
    hourly_methane = hourly.Variables(8).ValuesAsNumpy()

    hourly_data = {
        "observed_at": pd.date_range(
            start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
            end =  pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
            freq = pd.Timedelta(seconds = hourly.Interval()),
            inclusive = "left"
        ).tz_convert(response.Timezone().decode())
    }

    hourly_data["pm10"] = hourly_pm10
    hourly_data["pm2_5"] = hourly_pm2_5
    hourly_data["dust"] = hourly_dust
    hourly_data["carbon_dioxide"] = hourly_carbon_dioxide
    hourly_data["carbon_monoxide"] = hourly_carbon_monoxide
    hourly_data["nitrogen_dioxide"] = hourly_nitrogen_dioxide
    hourly_data["sulphur_dioxide"] = hourly_sulphur_dioxide
    hourly_data["ozone"] = hourly_ozone
    hourly_data["methane"] = hourly_methane

    df = pd.DataFrame(data = hourly_data)
    
    # ตัดข้อมูลอนาคต (Forecast) ที่ยังไม่ถึงเวลาปัจจุบันออก เก็บเฉพาะค่าที่เกิดขึ้นจริงแล้ว
    now = pd.Timestamp.now(tz="Asia/Bangkok")
    df = df[df["observed_at"] <= now].copy()

    if df.empty:
        raise ValueError("Error: No air quality data returned")

    # แปลงเป็น Timezone-naive เพื่อให้เก็บลง PostgreSQL TIMESTAMP ได้สะอาด
    df["observed_at"] = df["observed_at"].dt.tz_localize(None)
    df["ingested_at"] = now.tz_localize(None)

    return df

if __name__ == "__main__":
    df = fetch_openmeteo_aqi(past_days=7)
    print(df.info())
    print(df.tail())