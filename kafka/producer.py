"""Reliable Kafka JSON producer for synthetic advertising events."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("adpulse.kafka.producer")


ROOT = Path(__file__).resolve().parents[1]
GENERATOR_DIR = ROOT / "data-generator"
if str(GENERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(GENERATOR_DIR))

from event_contract import validate_event
from event_generator import AdvertisingEventGenerator


TOPIC_BY_EVENT = {
    "impression": "ad-impressions",
    "click": "ad-clicks",
    "conversion": "ad-conversions",
}


class AdvertisingProducer:
    def __init__(self, bootstrap_servers: str, timeout: float = 10.0) -> None:
        try:
            from confluent_kafka import Producer
        except ImportError as exc:
            raise RuntimeError("confluent-kafka is required; install requirements.txt") from exc

        self.timeout = timeout
        self.producer = Producer({
            "bootstrap.servers": bootstrap_servers,
            "client.id": "adpulse-event-generator",
            "enable.idempotence": True,
            "acks": "all",
            "retries": 10,
            "delivery.timeout.ms": 30000,
        })

    def delivery_report(self, error, message) -> None:
        if error is not None:
            logger.error("Kafka delivery failed: %s", error)
        else:
            logger.debug("Delivered to %s[%s]", message.topic(), message.partition())

    def publish(self, event: dict) -> None:
        validated = validate_event(event)
        topic = TOPIC_BY_EVENT[validated["event_type"]]
        payload = json.dumps(validated, separators=(",", ":")).encode("utf-8")
        self.producer.produce(
            topic,
            key=validated["campaign_id"].encode("utf-8"),
            value=payload,
            on_delivery=self.delivery_report,
        )
        self.producer.poll(0)

    def flush(self) -> int:
        remaining = self.producer.flush(self.timeout)
        if remaining:
            raise TimeoutError(f"{remaining} Kafka messages were not delivered")
        return remaining


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publish synthetic events to Kafka")
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--events-per-second", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--campaign-count", type=int, default=20)
    parser.add_argument("--duration-seconds", type=float, default=0)
    return parser.parse_args()


def main() -> int:
    arguments = parse_args()
    producer = AdvertisingProducer(arguments.bootstrap_servers)
    generator = AdvertisingEventGenerator(arguments.seed, arguments.campaign_count)
    interval = 1.0 / arguments.events_per_second
    deadline = time.monotonic() + arguments.duration_seconds if arguments.duration_seconds > 0 else None

    try:
        while deadline is None or time.monotonic() < deadline:
            started = time.monotonic()
            producer.publish(generator.generate_event())
            elapsed = time.monotonic() - started
            if elapsed < interval:
                time.sleep(interval - elapsed)
        producer.flush()
        return 0
    except (KeyboardInterrupt, TimeoutError) as exc:
        logger.warning("Producer stopped: %s", exc)
        producer.flush()
        return 0


if __name__ == "__main__":
    import os
    raise SystemExit(main())
