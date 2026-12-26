# Apache Airflow Orchestration

## DAGs

- `adpulse_historical_ingestion`: daily historical generation, quality validation, and medallion reprocessing.
- `adpulse_ml_training`: weekly CTR and conversion training, evaluation, and publication.
- `adpulse_daily_reporting`: daily quality, reporting, and failed-partition recovery.

## Streaming Boundary

Airflow does not launch or replace the continuous Kafka/Spark streaming pipeline. Streaming has independent checkpoints and is responsible for real-time bronze, silver, and gold writes.

## Retry and Recovery

DAG tasks use explicit retry counts and retry delays. Medallion recovery uses date and run-ID parameters to isolate reprocessing output.

## Running with Docker Compose

After the Airflow service is configured, place this project under `/opt/airflow` and mount `airflow/dags` and `scripts` into the Airflow containers. The ML DAG executes the versioned training script and publishes metadata presence information only after model training completes. The live ML packages must be installed before enabling scheduled training.

## Validation

The source DAG tests verify identifiers, schedules, task dependencies, and retry-oriented task structure. Live scheduling requires Airflow and a working executor/database environment.
