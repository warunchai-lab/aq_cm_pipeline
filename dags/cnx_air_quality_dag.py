from datetime import datetime, timedelta
import sys
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

sys.path.insert(0, "/opt/airflow/scripts")
from extract_load import run_el

default_args = {
    "owner": "warunchai",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="cnx_air_quality_incremental_elt",
    default_args=default_args,
    schedule_interval="15 * * * *",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    tags=["portfolio", "elt", "dbt", "chiang_mai"],
) as dag:

    t1 = PythonOperator(task_id="extract_and_load_raw", python_callable=run_etl)
    t2 = BashOperator(task_id="dbt_run", bash_command="cd /opt/airflow/dbt_project && dbt run --profiles-dir .")
    t3 = BashOperator(task_id="dbt_test", bash_command="cd /opt/airflow/dbt_project && dbt test --profiles-dir .")

    t1 >> t2 >> t3