"""Validated advertising event contract shared by generators and Kafka clients."""

from __future__ import annotations

from datetime import datetime
from typing import Final


EVENT_TYPES: Final = ("impression", "click", "conversion")
PLATFORMS: Final = ("web", "mobile_app", "connected_tv")
DEVICES: Final = ("desktop", "mobile", "tablet", "smart_tv")
COUNTRIES: Final = ("US", "GB", "DE", "IN", "CA", "AU", "BR", "FR")

REQUIRED_FIELDS: Final = (
    "event_id",
    "campaign_id",
    "advertiser_id",
    "user_id",
    "event_type",
    "timestamp",
    "platform",
    "device",
    "country",
    "ad_id",
    "cost",
    "revenue",
)


def validate_event(event: dict) -> dict:
    """Validate an event and return a normalized copy."""
    missing = [field for field in REQUIRED_FIELDS if field not in event]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    if event["event_type"] not in EVENT_TYPES:
        raise ValueError("Invalid event_type")
    if event["platform"] not in PLATFORMS:
        raise ValueError("Invalid platform")
    if event["device"] not in DEVICES:
        raise ValueError("Invalid device")
    if len(event["country"] or "") != 2 or not event["country"].isupper():
        raise ValueError("Invalid country")

    timestamp = event["timestamp"]
    if isinstance(timestamp, datetime):
        timestamp = timestamp.isoformat()
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Invalid timestamp") from exc

    cost = float(event["cost"])
    revenue = float(event["revenue"])
    if cost < 0 or revenue < 0:
        raise ValueError("Cost and revenue must be non-negative")

    normalized = dict(event)
    normalized["timestamp"] = parsed.isoformat()
    normalized["cost"] = round(cost, 6)
    normalized["revenue"] = round(revenue, 6)
    return normalized
