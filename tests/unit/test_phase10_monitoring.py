import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


metrics = load_module("adpulse_monitoring_metrics", ROOT / "monitoring" / "metrics.py")


def test_increment_is_safe_when_prometheus_is_unavailable():
    metrics.increment(None)


def test_gauge_is_safe_when_prometheus_is_unavailable():
    metrics.set_gauge(None, 123.0)


def test_grafana_dashboard_is_valid_json():
    dashboard = json.loads((ROOT / "monitoring" / "grafana" / "adpulse-dashboard.json").read_text(encoding="utf-8"))

    assert dashboard["title"] == "AdPulse Platform Operations"
    assert len(dashboard["panels"]) >= 5
