from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_clickhouse_schema_files_exist():
    assert (ROOT / "database" / "schemas" / "clickhouse.sql").is_file()
    assert (ROOT / "database" / "schemas" / "clickhouse_mvs.sql").is_file()


def test_clickhouse_query_definitions_exist():
    sql = (ROOT / "database" / "queries" / "analytics.sql").read_text(encoding="utf-8")

    for metric in ("ctr", "cpc", "cpm", "conversion_rate", "cpa", "roas"):
        assert metric in sql
