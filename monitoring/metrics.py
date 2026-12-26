"""Optional Prometheus metrics for AdPulse services."""

from __future__ import annotations


try:
    from prometheus_client import Counter, Gauge, Histogram
except ImportError:
    Counter = Gauge = Histogram = None


if Counter is not None:
    EVENTS_GENERATED = Counter("adpulse_events_generated_total", "Synthetic advertising events generated")
    EVENTS_PROCESSED = Counter("adpulse_events_processed_total", "Advertising events processed")
    FAILED_EVENTS = Counter("adpulse_failed_events_total", "Advertising events sent to the dead letter path")
    API_REQUESTS = Counter("adpulse_api_requests_total", "API requests", ["method", "path", "status"])
    API_LATENCY = Histogram("adpulse_api_latency_seconds", "API request latency", ["method", "path"])
    PROCESSING_LATENCY = Histogram("adpulse_processing_latency_seconds", "End-to-end event processing latency")
    PREDICTIONS = Counter("adpulse_ml_predictions_total", "ML predictions generated", ["model"])
    DATA_FRESHNESS_SECONDS = Gauge("adpulse_data_freshness_seconds", "Seconds since latest event was processed")
else:
    EVENTS_GENERATED = EVENTS_PROCESSED = FAILED_EVENTS = API_REQUESTS = API_LATENCY = PROCESSING_LATENCY = PREDICTIONS = DATA_FRESHNESS_SECONDS = None


def increment(counter, amount: float = 1.0, *labels: str) -> None:
    """Increment a metric if Prometheus client support is available."""
    if counter is None:
        return
    if labels:
        counter.labels(*labels).inc(amount)
    else:
        counter.inc(amount)


def set_gauge(gauge, value: float) -> None:
    """Set a gauge if Prometheus client support is available."""
    if gauge is not None:
        gauge.set(value)
