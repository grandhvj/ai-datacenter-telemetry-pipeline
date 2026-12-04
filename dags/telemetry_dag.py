"""Airflow-style DAG: schedules the telemetry pipeline hourly.
Requires apache-airflow to run under Airflow; the pipeline itself is stdlib-runnable via run_pipeline.py.
"""
try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    from datetime import datetime, timedelta
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from run_pipeline import main as run_pipeline_main
    with DAG("ai_datacenter_telemetry_pipeline", start_date=datetime(2026, 11, 1),
             schedule_interval="@hourly", catchup=False,
             default_args={"retries": 2, "retry_delay": timedelta(minutes=5)}) as dag:
        PythonOperator(task_id="run_telemetry_etl", python_callable=run_pipeline_main)
except ImportError:
    DAG = None  # Airflow not installed; pipeline still runs standalone.
