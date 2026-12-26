from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_deployment_files_exist():
    assert (ROOT / "docker-compose.yml").is_file()
    assert (ROOT / ".env.example").is_file()
    assert (ROOT / "scripts" / "validate_compose.py").is_file()


def test_no_real_secret_defaults_in_compose():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    for forbidden in ("AKIA", "Bearer ", "postgresql://"):
        assert forbidden not in compose
