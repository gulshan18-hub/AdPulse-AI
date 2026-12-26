from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_compose_contains_required_services():
    text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    for service in ("postgres", "kafka", "minio", "clickhouse", "api", "dashboard", "prometheus", "grafana"):
        assert f"  {service}:" in text


def test_compose_contains_persistent_volumes():
    text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    assert "postgres_data:" in text
    assert "kafka_data:" in text
    assert "clickhouse_data:" in text
    assert "healthcheck:" in text


def test_custom_dockerfiles_exist():
    docker = ROOT / "docker"

    for filename in ("api.Dockerfile", "dashboard.Dockerfile", "event-generator.Dockerfile", "spark.Dockerfile"):
        assert (docker / filename).is_file()
