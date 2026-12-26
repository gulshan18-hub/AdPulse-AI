"""Medallion lakehouse utility for Delta and Parquet paths."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


BRONZE_PATH = Path("data-lake/bronze/events")
SILVER_PATH = Path("data-lake/silver/events")
GOLD_PATH = Path("data-lake/gold/hourly_campaign_metrics")
QUALITY_PATH = Path("data-lake/quality")


def lineage_metadata(source: str, table: str, run_id: str) -> dict:
    """Build auditable lineage metadata for a materialization."""
    return {
        "source": source,
        "target": table,
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def validate_partition_plan(event_dates: Iterable[str]) -> list[str]:
    """Validate date partitions and return a sorted, de-duplicated list."""
    normalized = sorted({value for value in event_dates if len(value) == 10})
    return normalized


def write_batch_quality_report(frame, output_path: str = str(QUALITY_PATH), run_id: str = "manual") -> dict:
    """Write a small batch quality report when PySpark is available."""
    try:
        from pyspark.sql import functions as F
    except ImportError as exc:
        raise RuntimeError("PySpark is required for batch quality reports") from exc

    total = frame.count()
    duplicate_ids = (
        frame.groupBy("event_id").count()
        .where(F.col("count") > 1)
        .agg(F.sum("count").alias("duplicates"))
        .first()
    )
    invalid_events = frame.where(
        F.col("event_id").isNull()
        | F.col("campaign_id").isNull()
        | ~F.col("event_type").isin("impression", "click", "conversion")
        | F.col("timestamp").isNull()
    ).count()

    report = {
        "run_id": run_id,
        "total_records": total,
        "duplicate_records": int(duplicate_ids["duplicates"] or 0),
        "invalid_records": invalid_events,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    Path(output_path).mkdir(parents=True, exist_ok=True)
    import json

    output_file = Path(output_path) / f"quality_{run_id}.json"
    output_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def write_silver_delta(frame, output_path: str = str(SILVER_PATH), mode: str = "append"):
    """Write deduplicated silver records to Delta."""
    if not hasattr(frame, "write"):
        raise TypeError("A Spark DataFrame is required")

    return (
        frame.dropDuplicates(["event_id"])
        .write.format("delta")
        .mode(mode)
        .partitionBy("event_date", "campaign_id")
        .save(output_path)
    )


def write_gold_delta(frame, output_path: str = str(GOLD_PATH), mode: str = "append"):
    """Write gold campaign aggregates to Delta."""
    if not hasattr(frame, "write"):
        raise TypeError("A Spark DataFrame is required")

    return (
        frame.write.format("delta")
        .mode(mode)
        .partitionBy("event_date")
        .save(output_path)
    )
