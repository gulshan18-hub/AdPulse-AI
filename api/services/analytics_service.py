"""Analytics service with explicit unavailable behavior."""

from __future__ import annotations

from datetime import date


class AnalyticsUnavailableError(RuntimeError):
    pass


class AnalyticsService:
    def overview(self, start_date: date, end_date: date) -> dict:
        if start_date > end_date:
            raise ValueError("start_date must not be after end_date")
        return {
            "available": False,
            "message": "ClickHouse is not connected",
            "data": None,
        }

    def campaigns(self, start_date: date, end_date: date, limit: int = 100, offset: int = 0) -> dict:
        if limit < 1 or offset < 0:
            raise ValueError("limit must be positive and offset must be non-negative")
        return {"available": False, "message": "ClickHouse is not connected", "items": [], "limit": limit, "offset": offset}

    def dimension(self, name: str, start_date: date, end_date: date) -> dict:
        allowed = {"platform", "device", "geography", "trends"}
        if name not in allowed:
            raise ValueError("unsupported analytics dimension")
        return {"available": False, "message": "ClickHouse is not connected", "items": []}
