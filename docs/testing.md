# Testing and Benchmarking

## Full Dependency-Free Suite

```powershell
& .\.venv\Scripts\python.exe -m pytest tests -v
```

Some tests are skipped until optional runtimes are installed. Skips are not reported as passes.

## Phase-Specific Tests

```powershell
& .\.venv\Scripts\python.exe -m pytest tests/unit/test_phase2_generators.py tests/unit/test_phase2_historical.py -v
& .\.venv\Scripts\python.exe -m pytest tests/unit/test_phase5_queries.py tests/integration/test_phase5_clickhouse.py -v
& .\.venv\Scripts\python.exe -m pytest tests/unit/test_phase11_compose.py tests/integration/test_phase11_docker_layout.py -v
```

## Benchmark

```powershell
& .\.venv\Scripts\python.exe scripts\benchmark.py
```

The benchmark reports only locally measured generation and JSONL validation throughput. Kafka, Spark, ClickHouse, API, and end-to-end latency are not fabricated and require live infrastructure.

## Runtime Gaps

- PySpark and Java 17 runtime unavailable.
- ClickHouse client and daemon unavailable.
- FastAPI, Streamlit, Airflow, ML, and monitoring packages unavailable.
- Docker startup blocked by approximately 382 MB free disk capacity.
