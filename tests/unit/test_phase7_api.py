import importlib.util
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


analytics_service = load_module("adpulse_analytics_service", ROOT / "api" / "services" / "analytics_service.py")
ml_service = load_module("adpulse_ml_service", ROOT / "api" / "services" / "ml_service.py")


def test_analytics_empty_state_is_explicit():
    service = analytics_service.AnalyticsService()

    result = service.overview(date(2026, 12, 1), date(2026, 12, 24))

    assert result["available"] is False
    assert result["data"] is None


def test_analytics_rejects_invalid_range():
    service = analytics_service.AnalyticsService()

    try:
        service.overview(date(2026, 12, 24), date(2026, 12, 1))
    except ValueError:
        pass
    else:
        raise AssertionError("Reversed date range should be rejected")


def test_campaign_pagination_is_validated():
    service = analytics_service.AnalyticsService()

    try:
        service.campaigns(date(2026, 12, 1), date(2026, 12, 24), limit=0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero limit should be rejected")


def test_ml_service_reports_missing_model(tmp_path):
    service = ml_service.MLService(tmp_path)

    result = service.predict_ctr({"campaign_id": "campaign-1"})

    assert result["available"] is False
    assert result["probability"] is None
