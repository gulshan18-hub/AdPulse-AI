import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


api_client = load_module("adpulse_dashboard_api_client", ROOT / "dashboard" / "components" / "api_client.py")


def test_api_client_builds_url_parameters():
    client = api_client.APIClient("http://localhost:8000/")

    assert client.base_url == "http://localhost:8000"


def test_api_client_handles_unavailable_service():
    client = api_client.APIClient("http://127.0.0.1:1", timeout=0.1)

    result = client.get("/health")

    assert result["available"] is False
    assert "API unavailable" in result["message"]
