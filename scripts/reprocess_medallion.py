"""Documented batch reprocessing entry point for bronze data."""

from __future__ import annotations

import argparse


def parse_args() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Reprocess a bronze date range")
    parser.add_argument("--start-date", required=True)
    parser.add_argument("--end-date", required=True)
    parser.add_argument("--bronze-path", default="data-lake/bronze/events")
    parser.add_argument("--silver-path", default="data-lake/silver/events")
    parser.add_argument("--gold-path", default="data-lake/gold/hourly_campaign_metrics")
    parser.add_argument("--run-id", default="manual-reprocess")
    return parser


def main() -> int:
    args = parse_args().parse_args()
    try:
        import pyspark  # noqa: F401
    except ImportError:
        raise RuntimeError("PySpark and Delta dependencies are required for reprocessing")

    print(
        f"Reprocessing {args.start_date} through {args.end_date}: "
        f"bronze={args.bronze_path} silver={args.silver_path} gold={args.gold_path} run={args.run_id}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
