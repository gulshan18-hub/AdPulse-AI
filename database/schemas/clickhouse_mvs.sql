CREATE TABLE IF NOT EXISTS adpulse.campaign_hourly_events
(
    window_start DateTime,
    event_date Date,
    campaign_id String,
    platform LowCardinality(String),
    device LowCardinality(String),
    country LowCardinality(FixedString(2)),
    impressions UInt64,
    clicks UInt64,
    conversions UInt64,
    spend Float64,
    revenue Float64
)
ENGINE = SummingMergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, campaign_id, platform, device, country, window_start);

CREATE MATERIALIZED VIEW IF NOT EXISTS adpulse.campaign_hourly_mv TO adpulse.campaign_hourly_events
AS
SELECT
    toStartOfHour(event_time) AS window_start,
    event_date,
    campaign_id,
    platform,
    device,
    country,
    countIf(event_type = 'impression') AS impressions,
    countIf(event_type = 'click') AS clicks,
    countIf(event_type = 'conversion') AS conversions,
    sum(cost) AS spend,
    sum(revenue) AS revenue
FROM adpulse.ad_events
GROUP BY window_start, event_date, campaign_id, platform, device, country;
