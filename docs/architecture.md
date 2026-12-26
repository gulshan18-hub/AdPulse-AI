# AdPulse AI Architecture

## Runtime Flow

Advertising event sources feed an event generator, which publishes impressions, clicks, and conversions to Kafka. PySpark consumes Kafka records, validates and normalizes them, then writes bronze, silver, and gold Delta tables. Gold outputs are loaded into ClickHouse for low-latency analytics. The API and dashboard consume those analytics and ML predictions.

## Medallion Layers

- **Bronze:** append-only raw Kafka payloads, ingestion metadata, and dead-letter inputs.
- **Silver:** validated, normalized, deduplicated event records.
- **Gold:** campaign and time-window aggregates used by reporting and ML workflows.

## Processing Semantics

Kafka offsets and Spark checkpoints are intended to support recovery and resumable processing. Exact-once guarantees must be verified end to end for the selected source and sink because Spark checkpointing alone does not prove exactly-once behavior.

## Storage Boundaries

- MinIO stores Delta Lake and Parquet artifacts.
- Delta Lake provides transaction, schema, and reprocessing support.
- ClickHouse provides analytical serving tables.
- PostgreSQL is reserved for Airflow metadata and application metadata.

## Orchestration

Spark streaming is continuous and is not an Airflow DAG workload. Airflow schedules historical ingestion, quality checks, reporting, recovery, and model retraining.
