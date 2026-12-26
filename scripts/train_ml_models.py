"""Train CTR and conversion models from historical JSONL data."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train AdPulse CTR and conversion models")
    parser.add_argument("--input", type=Path, default=Path("data/historical/ad_events.jsonl"))
    parser.add_argument("--version", default="v1")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.input.is_file():
        raise RuntimeError(f"Training input is missing: {args.input}")

    events = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip()]

    try:
        from ml.ctr_prediction.train import train_ctr
        from ml.conversion_prediction.train import train_conversion
    except ImportError as exc:
        raise RuntimeError("ML runtime dependencies are required") from exc

    ctr = train_ctr(events, version=args.version)
    conversion = train_conversion(events, version=args.version)
    print(json.dumps({"ctr": ctr, "conversion": conversion}, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
