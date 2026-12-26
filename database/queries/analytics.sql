-- Campaign CTR, CPC, CPM, conversion rate, CPA, and ROAS
SELECT
    campaign_id,
    sum(impressions) AS impressions,
    sum(clicks) AS clicks,
    sum(conversions) AS conversions,
    sum(spend) AS spend,
    sum(revenue) AS revenue,
    if(sum(impressions) > 0, sum(clicks) / sum(impressions), 0) AS ctr,
    if(sum(clicks) > 0, sum(spend) / sum(clicks), 0) AS cpc,
    if(sum(impressions) > 0, sum(spend) * 1000 / sum(impressions), 0) AS cpm,
    if(sum(clicks) > 0, sum(conversions) / sum(clicks), 0) AS conversion_rate,
    if(sum(conversions) > 0, sum(spend) / sum(conversions), 0) AS cpa,
    if(sum(spend) > 0, sum(revenue) / sum(spend), 0) AS roas
FROM adpulse.campaign_hourly
WHERE event_date BETWEEN :start_date AND :end_date
GROUP BY campaign_id
ORDER BY spend DESC;

-- Daily spend and revenue
SELECT
    event_date,
    sum(spend) AS spend,
    sum(revenue) AS revenue,
    if(sum(spend) > 0, sum(revenue) / sum(spend), 0) AS roas
FROM adpulse.campaign_hourly
WHERE event_date BETWEEN :start_date AND :end_date
GROUP BY event_date
ORDER BY event_date;

-- Platform comparison
SELECT
    platform,
    sum(impressions) AS impressions,
    sum(clicks) AS clicks,
    sum(conversions) AS conversions,
    sum(spend) AS spend,
    if(sum(impressions) > 0, sum(clicks) / sum(impressions), 0) AS ctr
FROM adpulse.campaign_hourly
WHERE event_date BETWEEN :start_date AND :end_date
GROUP BY platform
ORDER BY spend DESC;

-- Device comparison
SELECT
    device,
    sum(impressions) AS impressions,
    sum(clicks) AS clicks,
    sum(conversions) AS conversions,
    sum(spend) AS spend,
    if(sum(impressions) > 0, sum(clicks) / sum(impressions), 0) AS ctr
FROM adpulse.campaign_hourly
WHERE event_date BETWEEN :start_date AND :end_date
GROUP BY device
ORDER BY spend DESC;

-- Geographic comparison
SELECT
    country,
    sum(impressions) AS impressions,
    sum(clicks) AS clicks,
    sum(conversions) AS conversions,
    sum(spend) AS spend,
    if(sum(clicks) > 0, sum(conversions) / sum(clicks), 0) AS conversion_rate
FROM adpulse.campaign_hourly
WHERE event_date BETWEEN :start_date AND :end_date
GROUP BY country
ORDER BY spend DESC;
