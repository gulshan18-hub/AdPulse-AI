"""Safe ClickHouse analytical query helpers."""

from __future__ import annotations

from datetime import date


METRIC_SELECT = """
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
WHERE event_date BETWEEN %(start_date)s AND %(end_date)s
  AND campaign_id IN %(campaign_ids)s
GROUP BY campaign_id
ORDER BY spend DESC
LIMIT %(limit)s OFFSET %(offset)s
"""


def campaign_metrics_query(start_date: date, end_date: date, campaign_ids: tuple[str, ...] = (), limit: int = 100, offset: int = 0) -> tuple[str, dict]:
    """Build parameterized campaign metric SQL."""
    if start_date > end_date:
        raise ValueError("start_date must not be after end_date")
    if limit < 1 or offset < 0:
        raise ValueError("limit must be positive and offset must be non-negative")

    if campaign_ids:
        date_filter = "  AND campaign_id IN %(campaign_ids)s"
    else:
        campaign_ids = ("",)
        date_filter = ""

    query = METRIC_SELECT.replace("  AND campaign_id IN %(campaign_ids)s", date_filter)
    parameters = {
        "start_date": start_date,
        "end_date": end_date,
        "campaign_ids": campaign_ids,
        "limit": limit,
        "offset": offset,
    }
    return query, parameters


def overview_query(start_date: date, end_date: date) -> tuple[str, dict]:
    query = """
    SELECT
        sum(impressions) AS impressions,
        sum(clicks) AS clicks,
        sum(conversions) AS conversions,
        sum(spend) AS spend,
        sum(revenue) AS revenue,
        if(sum(impressions) > 0, sum(clicks) / sum(impressions), 0) AS ctr,
        if(sum(clicks) > 0, sum(spend) / sum(clicks), 0) AS cpc,
        if(sum(impressions) > 0, sum(spend) * 1000 / sum(impressions), 0) AS cpm,
        if(sum(clicks) > 0, sum(conversions) / sum(clicks), 0) AS conversion_rate,
        if(sum(spend) > 0, sum(revenue) / sum(spend), 0) AS roas
    FROM adpulse.campaign_hourly
    WHERE event_date BETWEEN %(start_date)s AND %(end_date)s
    """
    return query, {"start_date": start_date, "end_date": end_date}
