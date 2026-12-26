"""Statistical and Isolation Forest anomaly detection hooks."""

from __future__ import annotations

from statistics import mean, pstdev


def statistical_anomalies(records: list[dict], value_key: str, z_threshold: float = 3.0) -> list[dict]:
    """Flag robust z-score signals without assigning confirmed-fraud labels."""
    if z_threshold <= 0:
        raise ValueError("z_threshold must be positive")
    values = [float(record[value_key]) for record in records]
    if not values:
        return []
    center = mean(values)
    spread = pstdev(values)
    if spread == 0:
        return []

    anomalies = []
    for record, value in zip(records, values, strict=True):
        z_score = (value - center) / spread
        if abs(z_score) >= z_threshold:
            anomalies.append({**record, "anomaly_score": z_score, "is_anomaly": 1})
    return anomalies


def isolation_forest(records: list[dict], value_keys: list[str], contamination: float = 0.01) -> list[dict]:
    """Run Isolation Forest when scikit-learn is installed."""
    try:
        import pandas as pd
        from sklearn.ensemble import IsolationForest
    except ImportError as exc:
        raise RuntimeError("pandas and scikit-learn are required for Isolation Forest") from exc

    if not records:
        return []
    frame = pd.DataFrame([{key: record[key] for key in value_keys} for record in records])
    model = IsolationForest(contamination=contamination, random_state=42)
    model.fit(frame)
    scores = model.decision_function(frame)
    predictions = model.predict(frame)

    return [
        {**record, "anomaly_score": float(score), "is_anomaly": int(prediction == -1)}
        for record, score, prediction in zip(records, scores, predictions, strict=True)
    ]
