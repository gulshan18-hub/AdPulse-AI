# Monitoring and Alerts

## Prometheus

Prometheus scrapes the FastAPI `/metrics` endpoint, event generator metrics, Kafka exporter, and ClickHouse exporter. The API metrics module is optional until `prometheus-client` is installed.

## Grafana

Grafana provisioning loads the Prometheus datasource and the AdPulse Platform Operations dashboard.

## Metrics

- Events generated
- Events processed
- Failed/dead-letter events
- End-to-end processing latency
- API request latency
- ML prediction volume
- Data freshness
- Kafka consumer lag (Kafka exporter)

## Alerts

- API unavailable
- Dead-letter event spike
- Processing latency above 30 seconds
- Data freshness above five minutes

No alert is considered validated until Prometheus and the exporters are running.
