"""Data quality checks for AdPulse Spark batches."""

from pyspark.sql import DataFrame, functions as F


REQUIRED_FIELDS = (
    "event_id", "campaign_id", "advertiser_id", "user_id", "event_type",
    "timestamp", "platform", "device", "country", "ad_id", "cost", "revenue",
)


def required_field_violations(frame: DataFrame) -> DataFrame:
    """Return missing-field quality violations as a summary frame."""
    checks = []
    for field in REQUIRED_FIELDS:
        if field in frame.columns:
            checks.append(
                F.sum(F.when(F.col(field).isNull() | (F.length(F.col(field).cast("string")) == 0), 1).otherwise(0)).alias(field)
            )
        else:
            checks.append(F.lit(1).alias(field))
    if not checks:
        return frame.limit(0)
    return frame.select(*checks)


def duplicate_event_count(frame: DataFrame) -> int:
    """Count event_id values that occur more than once."""
    duplicate_count = (
        frame.groupBy("event_id")
        .count()
        .filter(F.col("count") > 1)
        .agg(F.sum("count").alias("duplicates"))
        .first()
    )
    return int(duplicate_count["duplicates"] or 0)
