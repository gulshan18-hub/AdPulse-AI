"""Pydantic schemas for analytics API responses."""

from typing import Optional

try:
    from pydantic import BaseModel, ConfigDict, Field
except ImportError:
    class BaseModel:
        pass

    def Field(*args, **kwargs):
        return None


class EmptyState(BaseModel):
    available: bool = False
    message: str = "No analytics data is currently available"


class OverviewMetrics(BaseModel):
    impressions: int = 0
    clicks: int = 0
    conversions: int = 0
    spend: float = 0.0
    revenue: float = 0.0
    ctr: float = 0.0
    cpc: float = 0.0
    cpm: float = 0.0
    conversion_rate: float = 0.0
    cpa: float = 0.0
    roas: float = 0.0


class CampaignMetrics(OverviewMetrics):
    campaign_id: str


class PredictionRequest(BaseModel):
    campaign_id: str = Field(min_length=1)
    platform: str = Field(min_length=1)
    device: str = Field(min_length=1)
    country: str = Field(min_length=2, max_length=2)
    ad_id: str = Field(min_length=1)
    cost: float = Field(default=0.0, ge=0)
    revenue: float = Field(default=0.0, ge=0)


class PredictionResponse(BaseModel):
    model_name: str
    model_version: str
    probability: Optional[float] = None
    available: bool = False
    message: str
