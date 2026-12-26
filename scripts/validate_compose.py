"""Validate Docker Compose source configuration without starting containers."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    compose = ROOT / "docker-compose.yml"
    if not compose.is_file():
        print("Missing docker-compose.yml")
        return 1

    text = compose.read_text(encoding="utf-8")
    required_services = (
        "postgres:", "zookeeper:", "kafka:", "minio:", "clickhouse:",
        "api:", "dashboard:", "event-generator:", "prometheus:", "grafana:",
    )
    missing = [service for service in required_services if service not in text]
    if missing:
        print("Missing Compose services:", ", ".join(missing))
        return 1

    print("Docker Compose source validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
