"""AdPulse FastAPI application."""

try:
    from fastapi import FastAPI, Request
except ImportError as exc:
    raise RuntimeError("FastAPI is required to start the API service") from exc

from api.routes.analytics import router as analytics_router
from api.routes.ml import router as ml_router
from api.routes.streaming import router as streaming_router


app = FastAPI(
    title="AdPulse AI API",
    description="Real-time advertising analytics and machine learning API",
    version="0.1.0",
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "adpulse-api"}


@app.get("/metrics")
def metrics():
    try:
        from prometheus_client import generate_latest
        from starlette.responses import Response
    except ImportError:
        return {"available": False, "message": "prometheus-client is not installed"}
    return Response(content=generate_latest(), media_type="text/plain")


@app.middleware("http")
async def track_http_metrics(request: Request, call_next):
    import time

    started = time.monotonic()
    response = await call_next(request)
    elapsed = time.monotonic() - started

    try:
        from monitoring.metrics import API_LATENCY, API_REQUESTS
        if API_LATENCY is not None:
            API_LATENCY.labels(request.method, request.url.path).observe(elapsed)
        if API_REQUESTS is not None:
            API_REQUESTS.labels(request.method, request.url.path, str(response.status_code)).inc()
    except ImportError:
        pass

    return response


app.include_router(analytics_router)
app.include_router(ml_router)
app.include_router(streaming_router)
