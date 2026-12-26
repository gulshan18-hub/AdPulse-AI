"""FastAPI machine learning routes."""

try:
    from fastapi import APIRouter
except ImportError as exc:
    raise RuntimeError("FastAPI is required to import ML routes") from exc

from api.schemas.analytics import PredictionRequest
from api.services.ml_service import MLService


router = APIRouter(prefix="/api/v1/ml", tags=["machine-learning"])
service = MLService()


@router.get("/ctr-prediction")
def ctr_prediction_get(campaign_id: str):
    return service.predict_ctr({"campaign_id": campaign_id})


@router.post("/predict")
def predict(request: PredictionRequest):
    return service.predict_ctr(request.model_dump())


@router.get("/anomalies")
def anomalies():
    return service.anomalies()


@router.get("/model-metrics")
def model_metrics():
    return service.model_metrics()
