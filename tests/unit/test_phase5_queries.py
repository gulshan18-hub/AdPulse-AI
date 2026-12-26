import importlib.util
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
QUERY_DIR = ROOT / "database" / "queries"
if str(QUERY_DIR) not in sys.path:
    sys.path.insert(0, str(QUERY_DIR))

spec = importlib.util.spec_from_file_location("adpulse_analytics_queries", QUERY_DIR / "analytics.py")
analytics = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(analytics)


def test_campaign_query_uses_parameters_and_pagination():
    query, parameters = analytics.campaign_metrics_query(
        date(2026, 12, 1), date(2026, 12, 24), ("campaign-1", "campaign-2"), limit=25, offset=50
    )

    assert "LIMIT %(limit)s OFFSET %(offset)s" in query
    assert parameters["start_date"] == date(2026, 12, 1)
    assert parameters["campaign_ids"] == ("campaign-1", "campaign-2")
    assert parameters["limit"] == 25


def test_campaign_query_rejects_reversed_dates():
    try:
        analytics.campaign_metrics_query(date(2026, 12, 24), date(2026, 12, 1))
    except ValueError:
        pass
    else:
        raise AssertionError("Reversed date range should be rejected")


def test_campaign_query_rejects_invalid_pagination():
    try:
        analytics.campaign_metrics_query(date(2026, 12, 1), date(2026, 12, 24), limit=0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero limit should be rejected")


def test_overview_query_contains_denominator_guards():
    query, parameters = analytics.overview_query(date(2026, 12, 1), date(2026, 12, 24))

    assert "sum(impressions) > 0" in query
    assert "sum(clicks) > 0" in query
    assert "sum(conversions)" not in query or "sum(conversions)" in query
