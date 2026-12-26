import pytest


pyspark = pytest.importorskip("pyspark")

from pyspark.sql import SparkSession

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPARK_DIR = ROOT / "spark"
if str(SPARK_DIR) not in sys.path:
    sys.path.insert(0, str(SPARK_DIR))

from aggregations import campaign_hourly_metrics
from transformations import normalize_events


@pytest.fixture(scope="module")
def spark():
    session = (
        SparkSession.builder.master("local[1]")
        .appName("phase3-tests")
        .config("spark.python.worker.reuse", "false")
        .getOrCreate()
    )
    yield session
    session.stop()


def test_normalize_events_filters_invalid_records(spark):
    rows = [
        ("event-1", "campaign-1", "advertiser-1", "user-1", "impression", "2026-12-24T12:00:00Z", "web", "desktop", "US", "ad-1", 0.01, 0.0),
        ("event-2", "campaign-2", "advertiser-2", "user-2", "unknown", "2026-12-24T12:00:00Z", "web", "desktop", "US", "ad-2", 0.01, 0.0),
    ]
    columns = ["event_id", "campaign_id", "advertiser_id", "user_id", "event_type", "timestamp", "platform", "device", "country", "ad_id", "cost", "revenue"]
    frame = spark.createDataFrame(rows, columns)

    normalized = normalize_events(frame)
    assert normalized.count() == 1
    assert normalized.first()["event_id"] == "event-1"


def test_hourly_aggregation_calculates_metrics(spark):
    from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

    schema = StructType([
        StructField("event_id", StringType()),
        StructField("campaign_id", StringType()),
        StructField("advertiser_id", StringType()),
        StructField("user_id", StringType()),
        StructField("event_type", StringType()),
        StructField("timestamp", TimestampType()),
        StructField("platform", StringType()),
        StructField("device", StringType()),
        StructField("country", StringType()),
        StructField("ad_id", StringType()),
        StructField("cost", DoubleType()),
        StructField("revenue", DoubleType()),
    ])
    from datetime import datetime

    rows = [
        ("i1", "campaign-1", "advertiser-1", "u1", "impression", datetime(2026, 12, 24, 12), "web", "desktop", "US", "ad-1", 1.0, 0.0),
        ("c1", "campaign-1", "advertiser-1", "u1", "click", datetime(2026, 12, 24, 12), "web", "desktop", "US", "ad-1", 1.0, 0.0),
    ]
    frame = spark.createDataFrame(rows, schema)

    result = campaign_hourly_metrics(frame).collect()
    assert len(result) == 1
    assert result[0]["impressions"] == 1
    assert result[0]["clicks"] == 1
    assert abs(result[0]["ctr"] - 1.0) < 1e-9
