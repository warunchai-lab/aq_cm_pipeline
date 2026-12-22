# Chiang Mai Air Quality Automated ELT Pipeline

A containerized, hourly **ELT pipeline** that ingests Chiang Mai air quality data (PM2.5, PM10, dust, CO₂, CO, NO₂, SO₂, O₃, CH₄) from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) into **PostgreSQL**, transforms it into a **Star Schema** with **dbt**, and orchestrates execution with **Apache Airflow 3**.

---

## Architecture

```mermaid
flowchart LR
    API["Open-Meteo API<br/>(Chiang Mai Hourly)"]
    EL["Python EL<br/>(extract_load.py)"]
    RAW[("PostgreSQL 16<br/>raw.cnx_air_quality")]
    STG[("dbt Staging (View)<br/>stg_air_quality")]
    MART[("dbt Marts (Tables)<br/>dim_date & fct_hourly_aqi")]
    TEST["dbt Tests<br/>(unique, not_null)"]

    subgraph Docker["Docker Compose (Airflow 3 Hourly DAG)"]
        EL --> RAW --> STG --> MART --> TEST
    end

    API --> EL
```

---

## Key Highlights

- **Idempotent & Atomic Loads**: `DELETE-INSERT` over the incoming `observed_at` window inside a single SQLAlchemy transaction (`with engine.begin() as conn:`) prevents duplicate rows on retries.
- **Dynamic Load Mode**: Runs a **7-day initial backfill** when `raw.cnx_air_quality` is empty, then automatically switches to a **1-day incremental load**.
- **API Resilience & Hygiene**: Uses 5-minute HTTP caching (`requests-cache`), exponential-backoff retries, forecast filtering (`observed_at <= now`), and an `ingested_at` audit timestamp.
- **Layered Data Modeling & Testing**: `raw` → `analytics_staging.stg_air_quality` (*view*, cleans `NaN` & casts to `NUMERIC(10,2)`) → `analytics_marts` (*tables*: `dim_date`, `fct_hourly_aqi` with MD5 surrogate key & PM2.5 severity levels), validated by `dbt test`.

---

## Challenges & Debugging

1. **PostgreSQL Transaction Isolation (`schema "raw" does not exist`)**
   - *Cause:* `CREATE SCHEMA IF NOT EXISTS raw` ran inside `with engine.begin() as conn:` (uncommitted), while `df.to_sql(..., engine)` opened a second connection that could not see the uncommitted schema and broke `DELETE-INSERT` atomicity.
   - *Fix:* Passed `conn` directly to `to_sql` (supported in `pandas 3.1` + `SQLAlchemy 2.0`) so schema creation, `DELETE`, and `INSERT` execute in one atomic transaction.
2. **Airflow Container Missing `dbt` & Dependency Hygiene (`Exit Code 127`)**
   - *Cause:* `dbt_run` failed with `dbt: command not found` because the container had not been rebuilt after adding `dbt-postgres`, and the initial `requirements.txt` (from PowerShell `pip freeze`) was encoded in `UTF-16 LE` with pinned transitive packages that risked conflicting with Airflow 3.
   - *Fix:* Cleaned `requirements.txt` to UTF-8 with pinned top-level dependencies only and rebuilt with `docker compose up -d --build`.

---

## Quickstart

```bash
# 1. Build and start PostgreSQL + Airflow 3
docker compose up -d --build

# 2. Get the generated Airflow 3 admin password
docker exec aq_cm_airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
```

Open **http://localhost:8080** (`admin` / password from step 2), enable and trigger **`cnx_air_quality_incremental_elt`**, and inspect `raw`, `analytics_staging`, and `analytics_marts` in DBeaver (`localhost:5432`, DB: `warehouse_db`).

---

## Screenshots

![Airflow DAG](assets/airflow_dag.png)
![DBeaver Result](assets/dbeaver_query.png)

---

## Future Improvements

- Declare dbt `sources` (`_sources.yml`) for end-to-end lineage and source freshness checks.
- Compute incremental lookback dynamically from `MAX(observed_at)` to prevent data gaps after extended downtime.
- Separate the Airflow metadata DB from the analytics warehouse DB and manage credentials via `.env`.
