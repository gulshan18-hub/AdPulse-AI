"""Pure transformations for Spark advertising event processing."""

from typing import Iterable

from pyspark.sql import DataFrame, functions as F


AD_EVENT_SCHEMA_FIELDS = (
    "event_id", "campaign_id", "advertiser_id", "user_id", "event_type",
    "timestamp", "platform", "device", "country", "ad_id", "cost", "revenue",
)


def normalize_events(frame: DataFrame) -> DataFrame:
    """Normalize types and remove invalid event records."""
    normalized = (
        frame.withColumn("event_id", F.trim(F.col("event_id")))
        .withColumn("campaign_id", F.trim(F.col("campaign_id")))
        .withColumn("advertiser_id", F.trim(F.col("advertiser_id")))
        .withColumn("user_id", F.trim(F.col("user_id")))
        .withColumn("event_type", F.lower(F.trim(F.col("event_type"))))
        .withColumn("timestamp", F.to_timestamp(F.col("timestamp").cast("string")))
        .withColumn("platform", F.lower(F.trim(F.col("platform"))))
        .withColumn("device", F.lower(F.trim(F.col("device"))))
        .withColumn("country", F.upper(F.trim(F.col("country"))))
        .withColumn("cost", F.col("cost").cast("double"))
        .withColumn("revenue", F.col("revenue").cast("double"))
    )

    valid = (
        normalized["event_id"].isNotNull()
        & (F.length(normalized["event_id"] ) > 0)
        & normalized["campaign_id"].isNotNull()
        & normalized["advertiser_id"].isNotNull()
        & normalized["event_type"].isin("impression", "click", "conversion")
        & normalized["timestamp"].isNotNull()
        & normalized["cost"].isNotNull()
        & (normalized["cost"] >= 0)
        & normalized["revenue"].isNotNull()
        & (normalized["revenue"] >= 0)
        & normalized["platform"].isin("web", "mobile_app", "connected_tv")
        & normalized["device"].isin("desktop", "mobile", "tablet", "smart_tv")
        & (F.length(normalized["country"]) == 2)
    )
    return normalized.filter(valid)


def split_valid_and_invalid(frame: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Split a parsed frame into validated and dead-letter rows."""
    invalid_condition = (
        F.col("event_id").isNull()
        | F.col("campaign_id").isNull()
        | ~F.col("event_type").isin("impression", "click", "conversion")
        | F.col("timestamp").isNull()
    )
    return frame.filter(~invalid_condition), frame.filter(invalid_condition)
