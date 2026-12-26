"""FastAPI analytics routes."""

from datetime import date

try:
    from fastapi import APIRouter, Query
except ImportError as exc:
    raise RuntimeError("FastAPI and Pydantic are required to import API routes") from exc

from api.services.analytics_service import AnalyticsService


router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])
service = AnalyticsService()


@router.get("/overview")
def overview(start_date: date = Query(...), end_date: date = Query(...)):
    return service.overview(start_date, end_date)


@router.get("/campaigns")
def campaigns(
    start_date: date = Query(...),
    end_date: date = Query(...),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    return service.campaigns(start_date, end_date, limit, offset)


@router.get("/trends")
def trends(start_date: date = Query(...), end_date: date = Query(...)):
    return service.dimension("trends", start_date, end_date)


@router.get("/platforms")
def platforms(start_date: date = Query(...), end_date: date = Query(...)):
    return service.dimension("platform", start_date, end_date)


@router.get("/devices")
def devices(start_date: date = Query(...), end_date: date = Query(...)):
    return service.dimension("device", start_date, end_date)


@router.get("/geography")
def geography(start_date: date = Query(...), end_date: date = Query(...)):
    return service.dimension("geography", start_date, end_date)
