from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_prometheus_files_exist():
    prometheus = ROOT / "monitoring" / "prometheus"
    assert (prometheus / "prometheus.yml").is_file()
    assert (prometheus / "alerts.yml").is_file()


def test_grafana_files_exist():
    grafana = ROOT / "monitoring" / "grafana"
    assert (grafana / "datasources.yml").is_file()
    assert (grafana / "dashboards.yml").is_file()
    assert (grafana / "adpulse-dashboard.json").is_file()


def test_api_exposes_metrics_endpoint():
    main = (ROOT / "api" / "main.py").read_text(encoding="utf-8")

    assert '@app.get("/metrics")' in main
