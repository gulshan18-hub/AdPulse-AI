# Data Dictionary

## Advertising Event

| Field | Type | Description |
|---|---|---|
| event_id | UUID string | Unique synthetic event identifier |
| campaign_id | string | Advertising campaign identifier |
| advertiser_id | string | Synthetic advertiser identifier |
| user_id | string | Non-personal synthetic user identifier |
| event_type | enum | `impression`, `click`, or `conversion` |
| timestamp | ISO-8601 UTC | Event time |
| platform | enum | Web, mobile app, or connected TV platform |
| device | enum | Synthetic device category |
| country | ISO country code | Two-letter synthetic geography code |
| ad_id | string | Advertisement creative identifier |
| cost | decimal | Cost attributable to the event |
| revenue | decimal | Revenue attributable to the event |

## Core Metrics

- CTR = clicks / impressions
- CPC = spend / clicks
- CPM = spend / impressions * 1000
- Conversion rate = conversions / clicks
- CPA = spend / conversions
- ROAS = revenue / spend

Denominator-free event types must not be reused as numerator data without explicit campaign aggregation.
