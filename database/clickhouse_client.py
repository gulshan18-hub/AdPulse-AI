"""Optional ClickHouse connection helper."""

from __future__ import annotations

from typing import Any


class ClickHouseClient:
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8123,
        database: str = "adpulse",
        username: str = "adpulse",
        password: str = "",
    ) -> None:
        try:
            import clickhouse_connect
        except ImportError as exc:
            raise RuntimeError("clickhouse-connect is required for database connectivity") from exc

        self._client = clickhouse_connect.get_client(
            host=host,
            port=port,
            database=database,
            username=username,
            password=password,
        )

    def query(self, query: str, parameters: dict[str, Any] | None = None) -> list:
        result = self._client.query(query, parameters=parameters or {})
        return [dict(zip(result.column_names, row, strict=True)) for row in result.result_rows]

    def ping(self) -> bool:
        return bool(self._client.command("SELECT 1") == 1)
