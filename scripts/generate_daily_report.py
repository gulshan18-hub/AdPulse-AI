"""Generate a truthful daily campaign report artifact."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a daily AdPulse campaign report")
    parser.add_argument("--date", dest="report_date", required=True)
    parser.add_argument("--output", type=Path, default=Path("data/reports/daily_report.json"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        from database.clickhouse_client import ClickHouseClient
        client = ClickHouseClient()
        rows = client.query("SELECT * FROM adpulse.campaign_daily WHERE event_date = %(report_date)s", {"report_date": args.report_date})
    except (ImportError, RuntimeError) as exc:
        rows = []
        source_error = str(exc)
    else:
        source_error = None

    args.output.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "report_date": args.report_date,
        "available": bool(rows),
        "campaigns": rows,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_error": source_error,
    }
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
