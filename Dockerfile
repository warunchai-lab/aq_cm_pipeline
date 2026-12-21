FROM apache/airflow:2.10.2-3.12.10
USER root
RUN apt-get update && apt-get install -y --no-install-recommends git && apt-get clean
USER airflow
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt