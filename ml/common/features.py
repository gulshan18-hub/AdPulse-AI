"""Shared feature engineering for AdPulse ML models."""

from __future__ import annotations

from datetime import datetime
from typing import Iterable


CATEGORICAL_FEATURES = ("campaign_id", "platform", "device", "country", "ad_id")


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def engineer_features(events: Iterable[dict]) -> list[dict]:
    """Build leakage-safe features from event fields and event time."""
    feature_rows = []
    campaign_counts: dict[str, dict[str, float]] = {}

    for event in sorted(events, key=lambda item: parse_timestamp(item["timestamp"])):
        campaign_id = event["campaign_id"]
        aggregates = campaign_counts.setdefault(
            campaign_id,
            {"impressions": 0.0, "clicks": 0.0, "conversions": 0.0, "spend": 0.0, "revenue": 0.0},
        )
        timestamp = parse_timestamp(event["timestamp"])

        historical_ctr = aggregates["clicks"] / aggregates["impressions"] if aggregates["impressions"] else 0.0
        historical_conversion_rate = aggregates["conversions"] / aggregates["clicks"] if aggregates["clicks"] else 0.0

        feature_rows.append({
            "campaign_id": campaign_id,
            "advertiser_id": event["advertiser_id"],
            "platform": event["platform"],
            "device": event["device"],
            "country": event["country"],
            "ad_id": event["ad_id"],
            "hour": timestamp.hour,
            "day_of_week": timestamp.weekday(),
            "cost": float(event["cost"]),
            "revenue": float(event["revenue"]),
            "historical_ctr": historical_ctr,
            "historical_conversion_rate": historical_conversion_rate,
        })

        if event["event_type"] == "impression":
            aggregates["impressions"] += 1.0
        elif event["event_type"] == "click":
            aggregates["clicks"] += 1.0
        elif event["event_type"] == "conversion":
            aggregates["conversions"] += 1.0
        aggregates["spend"] += float(event["cost"])
        aggregates["revenue"] += float(event["revenue"])

    return feature_rows
