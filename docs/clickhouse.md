# ClickHouse Analytics

## Tables

- `ad_events`: deduplicated event serving table using ReplacingMergeTree.
- `campaign_hourly`: hourly campaign/platform/device/country counters.
- `campaign_daily`: daily platform serving aggregates.
- `ml_predictions`: CTR, conversion, and anomaly prediction results.

The materialized view in `clickhouse_mvs.sql` writes hourly counters from `ad_events`.

## Ordering and Partitioning

- Event data is partitioned monthly and ordered by date, campaign, and event ID.
- Hourly and daily aggregate tables use monthly partitions and campaign/date ordering keys.
- Low-cardinality dimensions reduce dictionary overhead.

## Metric Rules

- CTR is clicks divided by impressions only when impressions are positive.
- CPC is spend divided by clicks only when clicks are positive.
- CPM is spend divided by impressions multiplied by 1000.
- Conversion rate is conversions divided by clicks.
- CPA is spend divided by conversions.
- ROAS is revenue divided by spend.

No mixed event rows are used as metric numerators unless the event type is counted explicitly.

## Setup

```powershell
# After ClickHouse is running
Get-Content database\schemas\clickhouse.sql | docker exec -i clickhouse clickhouse-client --multiquery
Get-Content database\schemas\clickhouse_mvs.sql | docker exec -i clickhouse clickhouse-client --multiquery
```

Live ClickHouse connectivity is validated in the later Docker integration phase.
