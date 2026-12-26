import importlib.util
import json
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


producer = load_module("adpulse_producer", ROOT / "kafka" / "producer.py")
contract = load_module("adpulse_contract_integration", GENERATOR_DIR / "event_contract.py")
generator = load_module("adpulse_generator_integration", GENERATOR_DIR / "event_generator.py")


def test_topic_mapping_matches_event_type():
    assert producer.TOPIC_BY_EVENT["impression"] == "ad-impressions"
    assert producer.TOPIC_BY_EVENT["click"] == "ad-clicks"
    assert producer.TOPIC_BY_EVENT["conversion"] == "ad-conversions"


def test_json_payload_is_round_trippable():
    event = generator.AdvertisingEventGenerator(seed=5).generate_event()
    payload = json.dumps(contract.validate_event(event)).encode("utf-8")
    decoded = json.loads(payload.decode("utf-8"))

    assert contract.validate_event(decoded)["event_id"] == event["event_id"]
