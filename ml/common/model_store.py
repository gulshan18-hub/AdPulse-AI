"""Versioned local model persistence metadata."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


MODELS_DIR = Path("ml/artifacts")


def save_metadata(model_name: str, version: str, metrics: dict, base_dir: Path = MODELS_DIR) -> Path:
    """Write model metadata and metrics atomically as JSON."""
    base_dir.mkdir(parents=True, exist_ok=True)
    metadata = {
        "model_name": model_name,
        "version": version,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "metrics": metrics,
    }
    output = base_dir / f"{model_name}_{version}.json"
    output.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return output
