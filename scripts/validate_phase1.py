"""Validate the Phase 1 repository scaffold without third-party dependencies."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


EXPECTED_DIRECTORIES = (
    "data-generator",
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


def main() -> int:
    missing_directories = [item for item in EXPECTED_DIRECTORIES if not (ROOT / item).is_dir()]
    missing_files = [item for item in EXPECTED_FILES if not (ROOT / item).is_file()]

    if missing_directories or missing_files:
        if missing_directories:
            print("Missing directories:")
            print("\n".join(f"  - {item}" for item in missing_directories))
        if missing_files:
            print("Missing files:")
            print("\n".join(f"  - {item}" for item in missing_files))
        return 1

    print("Phase 1 scaffold validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
