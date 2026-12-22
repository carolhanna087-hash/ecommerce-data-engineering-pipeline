
from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/project"

default_args = {
    "owner": "data_engineering_team",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="ecommerce_data_pipeline",
    default_args=default_args,
    description="Online Retail II Bronze to Gold pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["ecommerce", "data-engineering"],
) as dag:

    ingest = BashOperator(
        task_id="ingest_data",
        bash_command=f"cd {PROJECT_DIR} && python src/ingest_data.py",
    )

    clean = BashOperator(
        task_id="clean_data",
        bash_command=f"cd {PROJECT_DIR} && python src/clean_data.py",
    )

    validate_silver = BashOperator(
        task_id="validate_data",
        bash_command=f"cd {PROJECT_DIR} && python src/validate_data.py",
    )

    integrate_fx = BashOperator(
        task_id="integrate_sales_fx",
        bash_command=f"cd {PROJECT_DIR} && python src/integrate_sales_fx.py",
    )

    build_gold = BashOperator(
        task_id="build_gold",
        bash_command=f"cd {PROJECT_DIR} && python src/build_gold.py",
    )

    validate_gold = BashOperator(
        task_id="validate_gold",
        bash_command=f"cd {PROJECT_DIR} && python src/validate_gold.py",
    )

    incremental_load = BashOperator(
    task_id="incremental_load",
    bash_command=f"cd {PROJECT_DIR} && python src/incremental_load.py",
   )

    (
        ingest >> clean >> validate_silver >> integrate_fx >> build_gold >> validate_gold >> incremental_load
    )
