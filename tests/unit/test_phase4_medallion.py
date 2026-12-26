import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "data-lake" / "medallion.py"


def load_module():
    spec = importlib.util.spec_from_file_location("adpulse_medallion", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


medallion = load_module()


def test_lineage_metadata_has_required_fields():
    metadata = medallion.lineage_metadata("kafka", "silver.events", "run-001")

    assert metadata["source"] == "kafka"
    assert metadata["target"] == "silver.events"
    assert metadata["run_id"] == "run-001"
    assert "created_at" in metadata


def test_partition_plan_is_sorted_and_unique():
    result = medallion.validate_partition_plan(["2026-12-24", "2026-12-22", "2026-12-24", "bad"])

    assert result == ["2026-12-22", "2026-12-24"]


def test_delta_writer_requires_spark_frame():
    try:
        medallion.write_silver_delta(object())
    except TypeError:
        pass
    else:
        raise AssertionError("Non-Spark frames should be rejected")
