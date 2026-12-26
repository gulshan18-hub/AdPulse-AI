import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ML_DIR = ROOT / "ml"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


features = load_module("adpulse_features", ML_DIR / "common" / "features.py")
metrics = load_module("adpulse_metrics", ML_DIR / "common" / "metrics.py")
anomalies = load_module("adpulse_anomalies", ML_DIR / "anomaly_detection" / "detect.py")


def sample_events():
    return [
        {"campaign_id": "campaign-1", "advertiser_id": "advertiser-1", "platform": "web", "device": "desktop", "country": "US", "ad_id": "ad-1", "timestamp": "2026-12-24T09:00:00Z", "cost": 1.0, "revenue": 0.0, "event_type": "impression"},
        {"campaign_id": "campaign-1", "advertiser_id": "advertiser-1", "platform": "web", "device": "desktop", "country": "US", "ad_id": "ad-1", "timestamp": "2026-12-24T10:00:00Z", "cost": 1.0, "revenue": 0.0, "event_type": "click"},
        {"campaign_id": "campaign-1", "advertiser_id": "advertiser-1", "platform": "web", "device": "desktop", "country": "US", "ad_id": "ad-1", "timestamp": "2026-12-24T11:00:00Z", "cost": 2.0, "revenue": 20.0, "event_type": "conversion"},
    ]


def test_historical_features_do_not_include_future_events():
    rows = features.engineer_features(sample_events())

    assert rows[0]["historical_ctr"] == 0.0
    assert rows[1]["historical_ctr"] == 0.0
    assert rows[2]["historical_ctr"] == 1.0


def test_confusion_metrics_are_calculated():
    result = metrics.confusion_counts([1, 0, 1, 0], [0.9, 0.8, 0.2, 0.1])

    assert result["true_positive"] == 1
    assert result["false_positive"] == 1
    assert result["false_negative"] == 1
    assert result["precision"] == 0.5


def test_statistical_anomaly_requires_positive_threshold():
    try:
        anomalies.statistical_anomalies([], "spend", z_threshold=0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero threshold should be rejected")


def test_statistical_anomaly_does_not_confirm_fraud():
    records = [{"campaign_id": "campaign-1", "spend": value} for value in (1.0, 1.0, 1.0, 100.0)]
    result = anomalies.statistical_anomalies(records, "spend", z_threshold=1.5)

    assert all("is_anomaly" in record and "anomaly_score" in record for record in result)
