"""Scheduled historical data ingestion and quality DAG."""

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
    "execution_timeout": timedelta(hours=2),
}


if DAG is not None:
    with DAG(
        dag_id="adpulse_historical_ingestion",
        description="Generate and validate a historical advertising event batch",
        default_args=DEFAULT_ARGS,
        start_date=datetime(2026, 1, 1),
        schedule="@daily",
        catchup=False,
        max_active_runs=1,
        tags=["adpulse", "historical", "data-quality"],
    ) as dag:
        generate = BashOperator(
            task_id="generate_historical_events",
            bash_command="python data-generator/historical_generator.py --event-count {{ var.value.get('HISTORICAL_EVENT_COUNT', 10000) }}",
        )
        validate = BashOperator(
            task_id="validate_data_quality",
            bash_command="python scripts/validate_phase1.py",
        )
        reprocess = BashOperator(
            task_id="reprocess_medallion",
            bash_command="python scripts/reprocess_medallion.py --start-date {{ ds }} --end-date {{ ds }} --run-id ingest-{{ run_id }}",
        )

        generate >> validate >> reprocess
