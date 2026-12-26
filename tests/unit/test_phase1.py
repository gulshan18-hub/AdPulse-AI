from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


EXPECTED_DIRECTORIES = (
    "data-generator",
    "kafka",
    "kafka/schemas",
    "spark",
    "data-lake/bronze",
    "data-lake/silver",
    "data-lake/gold",
    "ml/common",
    "ml/ctr_prediction",
    "ml/anomaly_detection",
    "ml/conversion_prediction",
    "api/routes",
    "api/services",
    "api/schemas",
    "dashboard/pages",
    "dashboard/components",
    "airflow/dags",
    "database/schemas",
    "database/queries",
    "monitoring/prometheus",
    "monitoring/grafana",
    "tests/unit",
    "tests/integration",
    "tests/end_to_end",
    "docker",
    "docs",
    "scripts",
)


EXPECTED_FILES = (
    "requirements.txt",
    "pyproject.toml",
    ".env.example",
    ".gitignore",
    "config.py",
    "README.md",
    "docs/architecture.md",
    "docs/data-dictionary.md",
    "docs/api-documentation.md",
    "docs/ml-documentation.md",
    "docs/deployment.md",
    "docs/PROJECT_PROGRESS.md",
)


def test_phase1_directory_structure_exists():
    missing = [directory for directory in EXPECTED_DIRECTORIES if not (ROOT / directory).is_dir()]
    assert not missing, f"Missing directories: {', '.join(missing)}"


def test_phase1_configuration_files_exist():
    missing = [filename for filename in EXPECTED_FILES if not (ROOT / filename).is_file()]
    assert not missing, f"Missing files: {', '.join(missing)}"


def test_environment_template_has_required_service_groups():
    env_template = (ROOT / ".env.example").read_text(encoding="utf-8")
    for required in ("KAFKA_BOOTSTRAP_SERVERS", "MINIO_ENDPOINT", "CLICKHOUSE_HOST", "POSTGRES_HOST"):
        assert required in env_template
