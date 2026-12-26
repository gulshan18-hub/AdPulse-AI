"""Conversion probability training hooks using XGBoost or Random Forest."""

from __future__ import annotations


def train_conversion(events: list[dict], version: str = "v1") -> dict:
    """Train conversion model; runtime dependencies are explicitly required."""
    try:
        import pandas as pd
        from sklearn.ensemble import RandomForestClassifier
    except ImportError as exc:
        raise RuntimeError("pandas and scikit-learn are required for conversion training") from exc

    if len(events) < 20:
        raise ValueError("At least 20 events are required for conversion training")

    from ml.common.features import engineer_features

    frame = pd.DataFrame(engineer_features(events))
    target = [int(event["event_type"] == "conversion") for event in sorted(events, key=lambda item: item["timestamp"])]
    categorical = ["campaign_id", "advertiser_id", "platform", "device", "country", "ad_id"]

    encoded = pd.get_dummies(frame, columns=categorical, dtype=float)
    split = int(len(encoded) * 0.8)
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    model.fit(encoded.iloc[:split], target[:split])
    probabilities = model.predict_proba(encoded.iloc[split:])[:, 1]

    predictions = (probabilities >= 0.5).astype(int)
    try:
        from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score
        metrics = {
            "roc_auc": float(roc_auc_score(target[split:], probabilities)),
            "precision": float(precision_score(target[split:], predictions, zero_division=0)),
            "recall": float(recall_score(target[split:], predictions, zero_division=0)),
            "f1": float(f1_score(target[split:], predictions, zero_division=0)),
        }
    except ValueError:
        metrics = {"roc_auc": 0.0, "precision": 0.0, "recall": 0.0, "f1": 0.0}

    return {"metrics": metrics, "model": model, "feature_count": len(encoded.columns)}
