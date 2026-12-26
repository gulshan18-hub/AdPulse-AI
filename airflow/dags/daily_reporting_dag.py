"""Daily campaign reporting and pipeline recovery DAG."""

from __future__ import annotations

from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.bash import BashOperator
except ImportError:
    DAG = None


DEFAULT_ARGS = {
    "owner": "adpulse",
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
}


if DAG is not None:
    with DAG(
        dag_id="adpulse_daily_reporting",
        description="Generate campaign report and recover failed medallion partitions",
        default_args=DEFAULT_ARGS,
        start_date=datetime(2026, 1, 1),
        schedule="0 1 * * *",
        catchup=False,
        max_active_runs=1,
        tags=["adpulse", "reporting", "recovery"],
    ) as dag:
        check_quality = BashOperator(task_id="check_data_quality", bash_command="python scripts/validate_phase1.py")
        generate_report = BashOperator(task_id="generate_daily_report", bash_command="python scripts/generate_daily_report.py --date {{ ds }}", retries=3)
        recover_failed_partitions = BashOperator(task_id="recover_failed_partitions", bash_command="python scripts/reprocess_medallion.py --start-date {{ ds }} --end-date {{ ds }} --run-id recovery-{{ run_id }}", retries=3)

        check_quality >> [generate_report, recover_failed_partitions]
