from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_dashboard_files_exist():
    assert (ROOT / "dashboard" / "app.py").is_file()
    assert (ROOT / "dashboard" / "components" / "api_client.py").is_file()
    assert (ROOT / "dashboard" / "components" / "charts.py").is_file()


def test_dashboard_sections_are_defined():
    app = (ROOT / "dashboard" / "app.py").read_text(encoding="utf-8")

    for section in ("Executive Overview", "Campaign Performance", "Advertising Analytics", "Machine Learning", "Pipeline Monitoring"):
        assert section in app
