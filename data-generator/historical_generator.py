"""Generate reproducible historical advertising event JSON Lines data."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from data_generator.event_generator import AdvertisingEventGenerator
except ModuleNotFoundError:
    from event_generator import AdvertisingEventGenerator


def generate_historical_file(
    output_path: Path,
    event_count: int,
    seed: int = 42,
    campaign_count: int = 20,
    start_time: datetime | None = None,
) -> Path:
    if event_count < 1:
        raise ValueError("event_count must be positive")

    generator = AdvertisingEventGenerator(seed=seed, campaign_count=campaign_count)
    base_time = start_time or datetime.now(timezone.utc)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as output:
        for index in range(event_count):
            event = generator.generate_event()
            event["timestamp"] = (base_time - timedelta(seconds=event_count - index)).isoformat().replace("+00:00", "Z")
            output.write(json.dumps(event, sort_keys=True) + "\n")

    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create historical synthetic advertising events")
    parser.add_argument("--output", type=Path, default=Path("data/historical/ad_events.jsonl"))
    parser.add_argument("--event-count", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--campaign-count", type=int, default=20)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    result = generate_historical_file(
        arguments.output,
        arguments.event_count,
        arguments.seed,
        arguments.campaign_count,
    )
    print(result)
