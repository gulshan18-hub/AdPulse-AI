# AdPulse AI

AdPulse AI is a production-inspired real-time advertising analytics and machine learning platform. It is designed around Kafka streaming, Spark processing, a Delta Lake medallion architecture, ClickHouse analytics, FastAPI, and Streamlit.

## Phase 1 Status

The repository scaffold, dependency selection, environment template, and architecture documentation are complete. Runtime modules are implemented incrementally in later phases.

## Architecture

```mermaid
flowchart LR
    G[Event Generator] --> K[Kafka]
    K --> S[PySpark Structured Streaming]
    S --> B[Bronze Delta Lake]
    B --> V[Silver Delta Lake]
    V --> O[Gold Delta Lake]
    O --> C[ClickHouse]
    C --> M[ML Engine]
    C --> A[FastAPI]
    A --> D[Streamlit]
    AF[Airflow] --> S
    AF --> M
    P[Prometheus] --> G
    P --> A
    P --> K
    P --> G1[Grafana]
```

## Technology Stack

- Python 3.12
- Apache Kafka
- Apache Spark Structured Streaming
- Delta Lake and Parquet
- MinIO
- ClickHouse
- PostgreSQL
- Apache Airflow
- Scikit-learn and XGBoost
- FastAPI
- Streamlit and Plotly
- Prometheus and Grafana
- Docker Compose

## Initial Setup

```powershell
cd "c:\Users\DELL\OneDrive\Desktop\Real-Time Ad Analytics Platform"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
pytest
```

For Docker, see [docs/deployment.md](docs/deployment.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Data dictionary](docs/data-dictionary.md)
- [Kafka configuration](docs/kafka.md)
- [Spark streaming](docs/spark-streaming.md)
- [Medallion lakehouse](docs/medallion.md)
- [ClickHouse analytics](docs/clickhouse.md)
- [ML methodology](docs/ml-methodology.md)
- [FastAPI service](docs/api.md)
- [Streamlit dashboard](docs/dashboard.md)
- [Airflow orchestration](docs/airflow.md)
- [Monitoring](docs/monitoring.md)
- [Docker deployment](docs/docker-deployment.md)
- [API documentation](docs/api-documentation.md)
- [ML documentation](docs/ml-documentation.md)
- [Deployment](docs/deployment.md)
- [Project progress](docs/PROJECT_PROGRESS.md)
