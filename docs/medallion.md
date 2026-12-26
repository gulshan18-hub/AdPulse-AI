# Medallion Data Lakehouse

## Bronze

Bronze stores raw Kafka payloads, Kafka topic/partition/offset metadata, ingestion timestamps, and event-date partitions. It is append-oriented and retained for replay.

## Silver

Silver stores validated, normalized, and deduplicated events. `event_id` is deduplicated. Storage is partitioned by event date and campaign ID for incremental processing.

## Gold

Gold stores campaign hourly metrics. It is partitioned by event date and includes impressions, clicks, conversions, spend, revenue, CTR, conversion rate, CPC, CPM, and ROAS.

## Incremental and Reprocessing Semantics

Streaming writes use checkpoint directories. Batch reprocessing reads a bronze date range, rebuilds silver, and recalculates gold for the affected partitions. Reprocessing must use isolated run IDs and avoid overwriting unrelated partitions.

## Retention

- Bronze: configured replay window, with manual archive or delete policy.
- Silver: retained according to analytical and compliance needs.
- Gold: retained as the primary reporting serving layer.

Actual deletion and compaction are scheduled only after MinIO/object storage and retention policies are deployed.

## Lineage

Each materialization records source, target table, run ID, and UTC creation time. Quality reports record total records, duplicate records, invalid records, and run ID.

## Reprocessing Command

```powershell
& .\.venv\Scripts\python.exe scripts\reprocess_medallion.py --start-date 2026-12-20 --end-date 2026-12-24 --run-id reprocess-001
```
