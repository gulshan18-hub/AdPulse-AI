"""Measure local event generation and JSONL processing throughput."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_DIR = ROOT / "data-generator"
if str(GENERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(GENERATOR_DIR))

from event_contract import validate_event
from event_generator import AdvertisingEventGenerator


def benchmark_generation(count: int = 10000, seed: int = 42) -> dict:
    if count < 1:
        raise ValueError("count must be positive")

    generator = AdvertisingEventGenerator(seed=seed)
    started = time.perf_counter()
    events = [validate_event(generator.generate_event()) for _ in range(count)]
    elapsed = time.perf_counter() - started

    return {
        "operation": "generation",
        "event_count": count,
        "elapsed_seconds": elapsed,
        "events_per_second": count / elapsed if elapsed else 0.0,
    }


def benchmark_jsonl_processing(input_path: Path) -> dict:
    if not input_path.is_file():
        raise RuntimeError(f"Input file is missing: {input_path}")

    started = time.perf_counter()
    processed = 0
    failed = 0
    with input_path.open("r", encoding="utf-8") as source:
        for line in source:
            try:
                validate_event(json.loads(line))
                processed += 1
            except (json.JSONDecodeError, ValueError):
                failed += 1

    elapsed = time.perf_counter() - started
    return {
        "operation": "jsonl_processing",
        "event_count": processed,
        "failed_events": failed,
        "elapsed_seconds": elapsed,
        "events_per_second": processed / elapsed if elapsed else 0.0,
    }


def main() -> int:
    generation = benchmark_generation()
    jsonl = ROOT / "data" / "historical" / "phase2_smoke.jsonl"
    processing = benchmark_jsonl_processing(jsonl) if jsonl.is_file() else {"operation": "jsonl_processing", "available": False}

    print(json.dumps({"generation": generation, "jsonl_processing": processing}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
