import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GENERATOR_PATH = ROOT / "data-generator" / "event_generator.py"
CONTRACT_PATH = ROOT / "data-generator" / "event_contract.py"
GENERATOR_DIR = ROOT / "data-generator"
if str(GENERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(GENERATOR_DIR))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


contract = load_module("adpulse_event_contract", CONTRACT_PATH)
generator_module = load_module("adpulse_event_generator", GENERATOR_PATH)


def test_event_contract_rejects_missing_fields():
    try:
        contract.validate_event({})
    except ValueError as exc:
        assert "Missing required fields" in str(exc)
    else:
        raise AssertionError("Missing fields should be rejected")


def test_event_contract_rejects_negative_cost():
    event = generator_module.AdvertisingEventGenerator(seed=7).generate_event()
    event["cost"] = -1
    try:
        contract.validate_event(event)
    except ValueError:
        pass
    else:
        raise AssertionError("Negative cost should be rejected")


def test_generator_is_reproducible():
    first = generator_module.AdvertisingEventGenerator(seed=42, campaign_count=10)
    second = generator_module.AdvertisingEventGenerator(seed=42, campaign_count=10)

    first_events = [first.generate_event() for _ in range(20)]
    second_events = [second.generate_event() for _ in range(20)]

    for first_event, second_event in zip(first_events, second_events, strict=True):
        first_event.pop("timestamp")
        second_event.pop("timestamp")

    assert first_events == second_events


def test_generated_events_cover_required_fields_and_types():
    generator = generator_module.AdvertisingEventGenerator(seed=99, campaign_count=5)
    events = [generator.generate_event() for _ in range(100)]

    assert all(set(contract.REQUIRED_FIELDS).issubset(event) for event in events)
    assert {event["event_type"] for event in events}.issubset(contract.EVENT_TYPES)
    assert all(event["campaign_id"].startswith("campaign-") for event in events)
