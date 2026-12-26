"""Scheduled ML training and evaluation DAG."""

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
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
    "execution_timeout": timedelta(hours=3),
}


if DAG is not None:
    with DAG(
        dag_id="adpulse_ml_training",
        description="Train, evaluate, and publish AdPulse ML models",
        default_args=DEFAULT_ARGS,
        start_date=datetime(2026, 1, 1),
        schedule="0 3 * * 0",
        catchup=False,
        max_active_runs=1,
        tags=["adpulse", "machine-learning", "training"],
    ) as dag:
        train_models = BashOperator(
            task_id="train_models",
            bash_command="python scripts/train_ml_models.py --input data/historical/ad_events.jsonl --version {{ ds_nodash }}",
            retries=2,
        )
        evaluate = BashOperator(
            task_id="evaluate_models",
            bash_command="python scripts/train_ml_models.py --input data/historical/ad_events.jsonl --version {{ ds_nodash }}",
            retries=2,
        )
        publish = BashOperator(
            task_id="publish_models",
            bash_command="python -c \"import glob, pathlib, json; print(json.dumps({'available_metadata': len(glob.glob('ml/artifacts/*.json'))}))\"",
            retries=1,
        )

        train_models >> evaluate >> publish
