import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "data-generator") not in sys.path:
    sys.path.insert(0, str(ROOT / "data-generator"))

from event_contract import validate_event
from event_generator import AdvertisingEventGenerator


def test_local_generation_validation_empty_state_flow(tmp_path):
    generator = AdvertisingEventGenerator(seed=123, campaign_count=3)
    output = tmp_path / "smoke.jsonl"

    with output.open("w", encoding="utf-8") as target:
        for _ in range(50):
            event = generator.generate_event()
            target.write(json.dumps(validate_event(event)) + "\n")

    lines = output.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 50
    assert all(validate_event(json.loads(line))["event_type"] in ("impression", "click", "conversion") for line in lines)
