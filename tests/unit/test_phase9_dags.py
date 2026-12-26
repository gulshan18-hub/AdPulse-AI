from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DAG_DIR = ROOT / "airflow" / "dags"


def read_dag(name: str) -> str:
    return (DAG_DIR / name).read_text(encoding="utf-8")


def test_historical_dag_dependencies_are_defined():
    dag = read_dag("historical_ingestion_dag.py")

    assert 'dag_id="adpulse_historical_ingestion"' in dag
    assert 'schedule="@daily"' in dag
    assert "generate_historical_events" in dag
    assert "validate_data_quality" in dag
    assert "reprocess_medallion" in dag
    assert "generate >> validate >> reprocess" in dag


def test_ml_dag_has_recovery_and_schedule():
    dag = read_dag("ml_training_dag.py")

    assert 'dag_id="adpulse_ml_training"' in dag
    assert 'schedule="0 3 * * 0"' in dag
    assert "train_models" in dag
    assert "evaluate_models" in dag
    assert "publish_models" in dag


def test_daily_dag_splits_report_and_recovery():
    dag = read_dag("daily_reporting_dag.py")

    assert 'dag_id="adpulse_daily_reporting"' in dag
    assert 'schedule="0 1 * * *"' in dag
    assert "generate_daily_report" in dag
    assert "recover_failed_partitions" in dag
