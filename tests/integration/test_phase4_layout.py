from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_medallion_directories_exist():
    for directory in ("bronze", "silver", "gold"):
        assert (ROOT / "data-lake" / directory).is_dir()


def test_medallion_documentation_exists():
    assert (ROOT / "docs" / "medallion.md").is_file()
