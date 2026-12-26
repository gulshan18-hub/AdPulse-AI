"""Streaming pipeline status route."""

try:
    from fastapi import APIRouter
except ImportError as exc:
    raise RuntimeError("FastAPI is required to import streaming routes") from exc


router = APIRouter(prefix="/api/v1/streaming", tags=["streaming"])


@router.get("/status")
def status():
    return {
        "available": False,
        "message": "Streaming metrics are not connected",
        "kafka": "unknown",
        "spark": "unknown",
    }
