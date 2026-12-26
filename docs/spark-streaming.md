# Spark Structured Streaming

## Pipeline

1. Kafka JSON is parsed with an explicit schema.
2. Missing or malformed values become dead-letter records.
3. Valid events are normalized and deduplicated by `event_id`.
4. Bronze JSON preserves raw Kafka payload and Kafka metadata.
5. Silver Delta stores normalized events partitioned by event date.
6. Gold Delta stores one-hour campaign windows partitioned for serving workloads.

## Event-Time Semantics

The pipeline uses `timestamp` as event time and a 10-minute watermark. Gold aggregations use 1-hour event-time windows. Late records after the watermark may be handled according to Spark's configured update/drop behavior and require replay if historical corrections are needed.

## Recovery

Each output uses a distinct checkpoint directory. Kafka offsets and streaming state are retained in those checkpoints. Reprocessing historical JSON is addressed with the historical batch workflow, not by restarting continuous streaming without a stable checkpoint.

## Running

```powershell
& .\.venv\Scripts\python.exe spark\streaming_pipeline.py --bootstrap-servers localhost:9092
```

## Exactly-Once Note

Checkpointing and idempotent sinks are not sufficient to claim exactly-once source-to-sink processing. The complete Kafka configuration, Spark sink, filesystem behavior, and downstream loading must be verified before making that guarantee.
