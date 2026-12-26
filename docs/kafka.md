# Kafka Configuration

## Topics

| Topic | Partition key | Partitions | Purpose |
|---|---|---:|---|
| `ad-impressions` | `campaign_id` | 6 | Impression events |
| `ad-clicks` | `campaign_id` | 6 | Click events |
| `ad-conversions` | `campaign_id` | 6 | Conversion events |
| `ad-events` | `campaign_id` | 12 | Combined event ingress / future routing |

## Partitioning

Campaign ID is the partition key so events for the same campaign remain ordered by producer partition. The dedicated topics simplify Spark routing and downstream debugging. The combined topic can be used for shared consumers that must inspect all event types.

## Delivery and Consumer Settings

- Idempotent producer with all-replica acknowledgements.
- JSON payloads encoded as UTF-8.
- Manual consumer offset commits after successful validation.
- Invalid or malformed payloads are logged as dead-letter candidates.
- Automatic offset reset starts at `earliest` for an empty consumer group.

## Schema Management

The JSON Schema in `kafka/schemas/ad_event.schema.json` is the local compatibility contract. A Confluent Schema Registry deployment can add subject names and compatibility policies in a later integration step. Schema changes must add fields compatibly or use explicit versioned subjects.

## Running

```powershell
# Producer
& .\.venv\Scripts\python.exe kafka\producer.py --bootstrap-servers localhost:9092 --events-per-second 100

# Consumer
& .\.venv\Scripts\python.exe kafka\consumer.py --bootstrap-servers localhost:9092 --max-messages 100

# Historical data
& .\.venv\Scripts\python.exe data-generator\historical_generator.py --event-count 10000
```
