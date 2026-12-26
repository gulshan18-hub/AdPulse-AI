# Docker Deployment

## Prerequisites

- Docker Desktop
- Docker Compose v2
- At least 20 GB free disk space for the reduced infrastructure set

## Setup

```powershell
Copy-Item .env.example .env
# Replace development placeholder values in .env

docker compose config --quiet
docker compose up -d postgres zookeeper kafka minio clickhouse prometheus grafana
docker compose up -d api dashboard event-generator
```

## Ports

- API: `8000`
- Dashboard: `8501`
- Kafka host listener: `29092`
- Kafka container listener: `9092`
- MinIO API: `9000`
- MinIO console: `9001`
- ClickHouse: `8123`
- Prometheus: `9090`
- Grafana: `9091`

## Volumes

PostgreSQL, Kafka, MinIO, ClickHouse, Prometheus, and Grafana use named volumes for persistent state.

## Validation

```powershell
docker compose config --quiet
python scripts/validate_compose.py
```

Containers should not be started until sufficient disk capacity is available. The current environment has too little free disk space for the full image set.
