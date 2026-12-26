"""Validated Kafka JSON consumer for local pipeline inspection and testing."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

logging.basicConfig(level="INFO", format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("adpulse.kafka.consumer")

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_DIR = ROOT / "data-generator"
if str(GENERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(GENERATOR_DIR))

from event_contract import validate_event


class AdvertisingConsumer:
    def __init__(
        self,
        bootstrap_servers: str,
        group_id: str,
        topics: list[str],
    ) -> None:
        try:
            from confluent_kafka import Consumer
        except ImportError as exc:
            raise RuntimeError("confluent-kafka is required; install requirements.txt") from exc

        self.consumer = Consumer({
            "bootstrap.servers": bootstrap_servers,
            "group.id": group_id,
            "enable.auto.commit": False,
            "enable.auto.offset.store": False,
            "auto.offset.reset": "earliest",
        })
        self.consumer.subscribe(topics)

    def run(self, max_messages: int = 0) -> int:
        received = 0
        try:
            while max_messages == 0 or received < max_messages:
                message = self.consumer.poll(1.0)
                if message is None:
                    continue
                if message.error():
                    logger.error("Kafka message error: %s", message.error())
                    continue

                try:
                    event = validate_event(json.loads(message.value().decode("utf-8")))
                except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
                    logger.warning("Dead-letter candidate %s[%s]: %s", message.topic(), message.partition(), exc)
                    continue

                print(json.dumps(event, sort_keys=True), flush=True)
                received += 1
                self.consumer.store_offsets(message=message)
                self.consumer.commit(message=message, asynchronous=False)
        except KeyboardInterrupt:
            logger.info("Consumer stopped")
        finally:
            self.consumer.close()
        return received


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Consume and validate advertising events")
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--group-id", default="adpulse-inspection")
    parser.add_argument("--topics", nargs="+", default=["ad-events", "ad-impressions", "ad-clicks", "ad-conversions"])
    parser.add_argument("--max-messages", type=int, default=0)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    AdvertisingConsumer(arguments.bootstrap_servers, arguments.group_id, arguments.topics).run(arguments.max_messages)
