FROM apache/airflow:3.4.1-python3.12
USER root
RUN apt-get update && apt-get install -y --no-install-recommends git && apt-get clean
USER airflow
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt