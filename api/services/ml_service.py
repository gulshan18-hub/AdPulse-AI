"""ML prediction service with explicit model availability checks."""

from __future__ import annotations

import json
from pathlib import Path


class MLService:
    def __init__(self, artifacts_dir: Path = Path("ml/artifacts")) -> None:
        self.artifacts_dir = artifacts_dir

    def predict_ctr(self, features: dict) -> dict:
        candidates = sorted(self.artifacts_dir.glob("ctr_*.joblib"))
        if not candidates:
            return {"available": False, "message": "No trained CTR model is available", "probability": None}

        try:
            import joblib
            model = joblib.load(candidates[-1])
        except (ImportError, OSError) as exc:
            raise RuntimeError("Unable to load trained CTR model") from exc

        try:
            import pandas as pd
        except ImportError as exc:
            raise RuntimeError("pandas is required for CTR prediction") from exc

        probability = float(model.predict_proba(pd.DataFrame([features]))[0, 1])
        version = candidates[-1].stem.removeprefix("ctr_")
        return {"available": True, "message": "Prediction generated", "probability": probability, "model_version": version}

    def anomalies(self) -> dict:
        return {"available": False, "message": "No anomaly model results are available", "items": []}

    def model_metrics(self) -> dict:
        files = sorted(self.artifacts_dir.glob("*.json"))
        metrics = []
        for file in files:
            try:
                metrics.append(json.loads(file.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                continue
        return {"available": bool(metrics), "items": metrics}
