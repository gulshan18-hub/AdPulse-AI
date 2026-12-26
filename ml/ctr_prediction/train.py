"""CTR model training with time-based validation and optional model packages."""

from __future__ import annotations

from pathlib import Path


try:
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score
except ImportError:
    pd = None


from ml.common.features import engineer_features
from ml.common.model_store import save_metadata


def time_split(events: list[dict], validation_fraction: float = 0.2) -> tuple[list[dict], list[dict]]:
    if not 0.0 < validation_fraction < 1.0:
        raise ValueError("validation_fraction must be between zero and one")
    if not events:
        return [], []

    ordered = sorted(events, key=lambda event: event["timestamp"])
    split = int(len(ordered) * (1.0 - validation_fraction))
    return ordered[:split], ordered[split:]


def train_ctr(events: list[dict], version: str = "v1", artifact_dir: Path | None = None) -> dict:
    """Train logistic CTR model and return metrics; requires scikit-learn."""
    if pd is None:
        raise RuntimeError("pandas and scikit-learn are required for CTR training")

    train, validation = time_split(events)
    if not train or not validation:
        raise ValueError("At least two time-separated records are required")

    def frame(items: list[dict]):
        features = engineer_features(items)
        frame = pd.DataFrame(features)
        target = [int(item["event_type"] == "click") for item in items]
        return frame, target

    train_frame, train_target = frame(train)
    validation_frame, validation_target = frame(validation)

    categorical = ["campaign_id", "advertiser_id", "platform", "device", "country", "ad_id"]
    numerical = ["hour", "day_of_week", "cost", "revenue", "historical_ctr", "historical_conversion_rate"]

    preprocessing = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("numerical", StandardScaler(), numerical),
    ])
    model = Pipeline([
        ("preprocessing", preprocessing),
        ("classifier", LogisticRegression(max_iter=500, class_weight="balanced")),
    ])
    model.fit(train_frame, train_target)

    probabilities = model.predict_proba(validation_frame)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    metrics = {
        "roc_auc": float(roc_auc_score(validation_target, probabilities)),
        "precision": float(precision_score(validation_target, predictions, zero_division=0)),
        "recall": float(recall_score(validation_target, predictions, zero_division=0)),
        "f1": float(f1_score(validation_target, predictions, zero_division=0)),
    }

    import joblib

    base_dir = artifact_dir or Path("ml/artifacts")
    base_dir.mkdir(parents=True, exist_ok=True)
    model_path = base_dir / f"ctr_{version}.joblib"
    joblib.dump(model, model_path)
    metadata_dir = save_metadata("ctr", version, metrics, base_dir)
    return {"metrics": metrics, "model_path": str(model_path), "metadata_path": str(metadata_dir)}
