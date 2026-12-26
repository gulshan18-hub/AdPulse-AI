"""Kafka to medallion PySpark Structured Streaming pipeline."""

from __future__ import annotations

import argparse
import json

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (
    DoubleType,
    StringType,
    StructField,
    StructType,
)

try:
    from .aggregations import campaign_hourly_metrics
    from .transformations import normalize_events
except ImportError:
    from aggregations import campaign_hourly_metrics
    from transformations import normalize_events


AD_EVENT_SCHEMA = StructType([
    StructField("event_id", StringType(), True),
    StructField("campaign_id", StringType(), True),
    StructField("advertiser_id", StringType(), True),
    StructField("user_id", StringType(), True),
    StructField("event_type", StringType(), True),
    StructField("timestamp", StringType(), True),
    StructField("platform", StringType(), True),
    StructField("device", StringType(), True),
    StructField("country", StringType(), True),
    StructField("ad_id", StringType(), True),
    StructField("cost", DoubleType(), True),
    StructField("revenue", DoubleType(), True),
])


def build_spark(app_name: str = "AdPulse-Structured-Streaming", master: str = "local[*]") -> SparkSession:
    builder = SparkSession.builder.appName(app_name).master(master)
    builder = builder.config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    builder = builder.config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    builder = builder.config("spark.sql.streaming.checkpointLocation", "checkpoints/spark")
    return builder.getOrCreate()


def parse_kafka_stream(spark: SparkSession, bootstrap_servers: str, topics: str):
    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", bootstrap_servers)
        .option("subscribe", topics)
        .option("startingOffsets", "earliest")
        .load()
    )

    parsed = (
        raw.select(
            F.from_json(F.col("value").cast("string"), AD_EVENT_SCHEMA).alias("event"),
            F.col("topic"), F.col("partition"), F.col("offset"), F.col("timestamp").alias("kafka_timestamp"),
        )
        .select("event.*", "topic", "partition", "offset", "kafka_timestamp")
    )
    return parsed


def split_valid_records(parsed):
    valid = normalize_events(parsed)
    valid_ids = valid.select("event_id")
    invalid = parsed.join(valid_ids, on="event_id", how="left_anti")
    return valid, invalid


def write_bronze_stream(raw, output_path: str, checkpoint_path: str):
    """Persist raw Kafka payloads for reprocessing and lineage."""
    bronze = raw.select(
        F.col("value").cast("string").alias("raw_value"),
        F.col("topic"),
        F.col("partition"),
        F.col("offset"),
        F.col("timestamp").alias("kafka_timestamp"),
        F.to_date(F.col("timestamp")).alias("event_date"),
    )
    return (
        bronze.writeStream.format("json")
        .outputMode("append")
        .option("checkpointLocation", checkpoint_path)
        .partitionBy("event_date")
        .trigger(processingTime="10 seconds")
        .start(output_path)
    )


def write_silver_stream(valid, output_path: str, checkpoint_path: str, mode: str = "append"):
    return (
        valid.writeStream
        .format("delta")
        .outputMode(mode)
        .option("checkpointLocation", checkpoint_path)
        .partitionBy("event_date")
        .trigger(processingTime="10 seconds")
        .start(output_path)
    )


def write_dead_letters(invalid, output_path: str, checkpoint_path: str):
    return (
        invalid.writeStream.format("json")
        .outputMode("append")
        .option("checkpointLocation", checkpoint_path)
        .trigger(processingTime="10 seconds")
        .start(output_path)
    )


def write_gold_stream(valid, output_path: str, checkpoint_path: str):
    metrics = campaign_hourly_metrics(valid)
    return (
        metrics.writeStream.format("delta")
        .outputMode("append")
        .option("checkpointLocation", checkpoint_path)
        .trigger(processingTime="30 seconds")
        .start(output_path)
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run AdPulse Kafka Structured Streaming")
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--topics", default="ad-events,ad-impressions,ad-clicks,ad-conversions")
    parser.add_argument("--silver-path", default="data-lake/silver/events")
    parser.add_argument("--gold-path", default="data-lake/gold/hourly_campaign_metrics")
    parser.add_argument("--dead-letter-path", default="data-lake/bronze/dead-letter")
    parser.add_argument("--checkpoint-root", default="checkpoints/spark")
    parser.add_argument("--master", default="local[*]")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    spark = build_spark(master=args.master)
    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", args.bootstrap_servers)
        .option("subscribe", args.topics)
        .option("startingOffsets", "earliest")
        .load()
    )
    parsed = parse_kafka_stream(spark, args.bootstrap_servers, args.topics)
    valid, invalid = split_valid_records(parsed)

    valid_with_date = valid.withColumn("event_date", F.to_date("timestamp"))

    bronze = write_bronze_stream(raw, "data-lake/bronze/events", f"{args.checkpoint_root}/bronze")
    silver = write_silver_stream(valid_with_date, args.silver_path, f"{args.checkpoint_root}/silver")
    gold = write_gold_stream(valid, args.gold_path, f"{args.checkpoint_root}/gold")
    dead_letter = write_dead_letters(invalid, args.dead_letter_path, f"{args.checkpoint_root}/dead-letter")

    try:
        spark.streams.awaitAnyTermination()
    finally:
        for query in (bronze, silver, gold, dead_letter):
            if query.isActive:
                query.stop()
        spark.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
