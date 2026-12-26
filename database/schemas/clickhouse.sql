CREATE DATABASE IF NOT EXISTS adpulse;

CREATE TABLE IF NOT EXISTS adpulse.ad_events
(
    event_id String,
    event_time DateTime64(3, 'UTC'),
    event_date Date DEFAULT toDate(event_time),
    event_type LowCardinality(String),
    campaign_id String,
    advertiser_id String,
    user_id String,
    platform LowCardinality(String),
    device LowCardinality(String),
    country LowCardinality(FixedString(2)),
    ad_id String,
    cost Float64,
    revenue Float64
)
ENGINE = ReplacingMergeTree(event_time)
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, campaign_id, event_id)
SETTINGS index_granularity = 8192;

CREATE TABLE IF NOT EXISTS adpulse.campaign_hourly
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

CREATE TABLE IF NOT EXISTS adpulse.campaign_daily
(
    event_date Date,
    campaign_id String,
    advertiser_id String,
    platform LowCardinality(String),
    impressions UInt64,
    clicks UInt64,
    conversions UInt64,
    spend Float64,
    revenue Float64
)
ENGINE = SummingMergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, campaign_id, advertiser_id, platform);

CREATE TABLE IF NOT EXISTS adpulse.ml_predictions
(
    prediction_time DateTime64(3, 'UTC'),
    model_name LowCardinality(String),
    model_version String,
    event_id String,
    campaign_id String,
    probability Float64,
    anomaly_score Nullable(Float64),
    is_anomaly UInt8
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(prediction_time)
ORDER BY (model_name, campaign_id, event_id, prediction_time);
