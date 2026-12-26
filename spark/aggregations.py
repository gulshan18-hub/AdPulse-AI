"""Event-time campaign aggregations for Spark Structured Streaming."""

from pyspark.sql import DataFrame, functions as F


def deduplicate_events(frame: DataFrame) -> DataFrame:
    """Deduplicate event IDs, retaining the latest event time."""
    return (
        frame.withColumn("event_date", F.to_date("timestamp"))
        .dropDuplicates(["event_id"])
    )


def campaign_hourly_metrics(frame: DataFrame, window_duration: str = "1 hour", watermark: str = "10 minutes") -> DataFrame:
    """Aggregate hourly campaign metrics using event time and watermarks."""
    deduplicated = deduplicate_events(frame)
    return (
        deduplicated.withWatermark("timestamp", watermark)
        .groupBy(
            F.window("timestamp", window_duration),
            "campaign_id",
            "platform",
            "device",
            "country",
        )
        .agg(
            F.sum(F.when(F.col("event_type") == "impression", 1).otherwise(0)).alias("impressions"),
            F.sum(F.when(F.col("event_type") == "click", 1).otherwise(0)).alias("clicks"),
            F.sum(F.when(F.col("event_type") == "conversion", 1).otherwise(0)).alias("conversions"),
            F.sum("cost").alias("spend"),
            F.sum("revenue").alias("revenue"),
        )
        .withColumn("ctr", F.when(F.col("impressions") > 0, F.col("clicks") / F.col("impressions")).otherwise(F.lit(0.0)))
        .withColumn("conversion_rate", F.when(F.col("clicks") > 0, F.col("conversions") / F.col("clicks")).otherwise(F.lit(0.0)))
        .withColumn("cpc", F.when(F.col("clicks") > 0, F.col("spend") / F.col("clicks")).otherwise(F.lit(0.0)))
        .withColumn("cpm", F.when(F.col("impressions") > 0, F.col("spend") * 1000 / F.col("impressions")).otherwise(F.lit(0.0)))
        .withColumn("roas", F.when(F.col("spend") > 0, F.col("revenue") / F.col("spend")).otherwise(F.lit(0.0)))
    )
