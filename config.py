"""Environment-based application settings for AdPulse AI."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings loaded from environment variables or .env files."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    seed: int = 42

    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_group_id: str = "adpulse-spark-stream"

    minio_endpoint: str = "http://localhost:9000"
    minio_access_key: str = Field(default="change-me", repr=False)
    minio_secret_key: str = Field(default="change-me", repr=False)

    clickhouse_host: str = "localhost"
    clickhouse_port: int = 8123
    clickhouse_database: str = "adpulse"
    clickhouse_user: str = "adpulse"
    clickhouse_password: str = Field(default="change-me", repr=False)

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "adpulse"
    postgres_user: str = "adpulse"
    postgres_password: str = Field(default="change-me", repr=False)

    spark_master: str = "local[*]"

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    dashboard_refresh_seconds: int = 30

    events_per_second: int = 100
    campaign_count: int = 20


settings = Settings()
