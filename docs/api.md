# FastAPI Service

## Running

```powershell
& .\.venv\Scripts\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive documentation is available at `/docs` when FastAPI dependencies are installed.

## Health

`GET /health` returns service readiness only. It does not report ClickHouse or Kafka readiness as healthy unless those integrations are implemented and checked.

## Analytics

- `GET /api/v1/analytics/overview`
- `GET /api/v1/analytics/campaigns`
- `GET /api/v1/analytics/trends`
- `GET /api/v1/analytics/platforms`
- `GET /api/v1/analytics/devices`
- `GET /api/v1/analytics/geography`

Each analytics route returns an explicit unavailable state until ClickHouse is connected.

## Machine Learning

- `GET /api/v1/ml/ctr-prediction`
- `POST /api/v1/ml/predict`
- `GET /api/v1/ml/anomalies`
- `GET /api/v1/ml/model-metrics`

Predictions are unavailable until a versioned model artifact exists. Anomalies are not fraud-confirmation results.

## Streaming

`GET /api/v1/streaming/status` reports unknown status until a Kafka/Spark monitoring integration is connected.
