import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GENERATOR_DIR = ROOT / "data-generator"
if str(GENERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(GENERATOR_DIR))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


historical = load_module("adpulse_historical", GENERATOR_DIR / "historical_generator.py")


def test_historical_generation_writes_jsonl(tmp_path):
    output = historical.generate_historical_file(tmp_path / "events.jsonl", event_count=25, seed=12)

    lines = output.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 25


def test_historical_generation_rejects_empty_count(tmp_path):
    try:
        historical.generate_historical_file(tmp_path / "events.jsonl", event_count=0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero event count should be rejected")
