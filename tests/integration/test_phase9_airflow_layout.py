from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_airflow_dag_files_exist():
    dag_dir = ROOT / "airflow" / "dags"

    for filename in ("historical_ingestion_dag.py", "ml_training_dag.py", "daily_reporting_dag.py"):
        assert (dag_dir / filename).is_file()


def test_dags_do_not_replace_continuous_streaming():
    sources = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "airflow" / "dags").glob("*.py")
    )

    assert "historical" in sources
    assert "training" in sources
    assert "recovery" in sources
