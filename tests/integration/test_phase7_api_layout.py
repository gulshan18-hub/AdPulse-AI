from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_api_module_layout_exists():
    for filename in ("main.py",):
        assert (ROOT / "api" / filename).is_file()
    for directory in ("routes", "services", "schemas"):
        assert (ROOT / "api" / directory).is_dir()


def test_api_routes_define_required_endpoints():
    analytics = (ROOT / "api" / "routes" / "analytics.py").read_text(encoding="utf-8")
    ml = (ROOT / "api" / "routes" / "ml.py").read_text(encoding="utf-8")
    streaming = (ROOT / "api" / "routes" / "streaming.py").read_text(encoding="utf-8")

    for route in ("/overview", "/campaigns", "/trends", "/platforms", "/devices", "/geography"):
        assert route in analytics
    for route in ("/ctr-prediction", "/predict", "/anomalies", "/model-metrics"):
        assert route in ml
    assert "/status" in streaming
