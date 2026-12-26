import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SPARK_DIR = ROOT / "spark"


def test_phase3_modules_exist():
    for filename in ("transformations.py", "aggregations.py", "data_quality.py", "streaming_pipeline.py"):
        assert (SPARK_DIR / filename).is_file()


def test_streaming_pipeline_declares_expected_topics_and_outputs():
    text = (SPARK_DIR / "streaming_pipeline.py").read_text(encoding="utf-8")
    for expected in ("ad-events,ad-impressions,ad-clicks,ad-conversions", "silver", "gold", "dead-letter"):
        assert expected in text
