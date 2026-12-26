from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_ml_module_layout_exists():
    for directory in ("common", "ctr_prediction", "anomaly_detection", "conversion_prediction"):
        assert (ROOT / "ml" / directory).is_dir()


def test_ml_runtime_files_exist():
    expected = (
        ROOT / "ml" / "common" / "features.py",
        ROOT / "ml" / "common" / "metrics.py",
        ROOT / "ml" / "common" / "model_store.py",
        ROOT / "ml" / "ctr_prediction" / "train.py",
        ROOT / "ml" / "anomaly_detection" / "detect.py",
        ROOT / "ml" / "conversion_prediction" / "train.py",
    )
    assert all(path.is_file() for path in expected)
