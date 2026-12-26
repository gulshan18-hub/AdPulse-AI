"""Configurable synthetic advertising event generator."""

from __future__ import annotations

import argparse
import json
import random
import signal
import time
import uuid
from datetime import datetime, timezone
from typing import Iterator

try:
    from data_generator.event_contract import COUNTRIES, DEVICES, PLATFORMS, validate_event
except ModuleNotFoundError:
    from event_contract import COUNTRIES, DEVICES, PLATFORMS, validate_event


class AdvertisingEventGenerator:
    def __init__(
        self,
        seed: int = 42,
        campaign_count: int = 20,
        advertiser_count: int = 8,
        impression_probability: float = 0.055,
        conversion_probability: float = 0.12,
    ) -> None:
        if campaign_count < 1:
            raise ValueError("campaign_count must be positive")
        self.random = random.Random(seed)
        self.campaign_count = campaign_count
        self.advertiser_count = advertiser_count
        self.impression_probability = impression_probability
        self.conversion_probability = conversion_probability

    def generate_event(self) -> dict:
        campaign_number = self.random.randint(1, self.campaign_count)
        campaign_id = f"campaign-{campaign_number}"
        advertiser_id = f"advertiser-{((campaign_number - 1) % self.advertiser_count) + 1}"
        platform = self.random.choices(PLATFORMS, weights=(55, 38, 7), k=1)[0]
        device_weights = {"web": (70, 20, 9, 1), "mobile_app": (5, 78, 15, 2), "connected_tv": (2, 8, 5, 85)}
        device = self.random.choices(DEVICES, weights=device_weights[platform], k=1)[0]

        roll = self.random.random()
        if roll < self.impression_probability:
            if self.random.random() < self.conversion_probability:
                event_type = "conversion"
            else:
                event_type = "click"
        else:
            event_type = "impression"

        if event_type == "impression":
            cost = self.random.uniform(0.0008, 0.006)
            revenue = 0.0
        elif event_type == "click":
            cost = self.random.uniform(0.15, 1.25)
            revenue = 0.0
        else:
            cost = self.random.uniform(0.25, 2.5)
            revenue = self.random.uniform(8.0, 180.0)

        event = {
            "event_id": str(uuid.UUID(int=self.random.getrandbits(128), version=4)),
            "campaign_id": campaign_id,
            "advertiser_id": advertiser_id,
            "user_id": f"synthetic-user-{self.random.randint(1, 100000)}",
            "event_type": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "platform": platform,
            "device": device,
            "country": self.random.choice(COUNTRIES),
            "ad_id": f"ad-{self.random.randint(1, max(1, self.campaign_count * 3))}",
            "cost": round(cost, 6),
            "revenue": round(revenue, 6),
        }
        return validate_event(event)

    def stream(self, events_per_second: int) -> Iterator[dict]:
        if events_per_second < 1:
            raise ValueError("events_per_second must be positive")
        interval = 1.0 / events_per_second
        while True:
            started = time.monotonic()
            yield self.generate_event()
            elapsed = time.monotonic() - started
            if elapsed < interval:
                time.sleep(interval - elapsed)


def run_console(events_per_second: int, seed: int, campaign_count: int) -> None:
    generator = AdvertisingEventGenerator(seed=seed, campaign_count=campaign_count)
    running = True

    def stop(_signum, _frame) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    for event in generator.stream(events_per_second):
        if not running:
            break
        print(json.dumps(event), flush=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate synthetic advertising events")
    parser.add_argument("--events-per-second", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--campaign-count", type=int, default=20)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    run_console(arguments.events_per_second, arguments.seed, arguments.campaign_count)
