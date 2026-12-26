"""Validate local Prometheus and Grafana configuration files."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    required = (
        ROOT / "monitoring" / "prometheus" / "prometheus.yml",
        ROOT / "monitoring" / "prometheus" / "alerts.yml",
        ROOT / "monitoring" / "grafana" / "datasources.yml",
        ROOT / "monitoring" / "grafana" / "dashboards.yml",
        ROOT / "monitoring" / "grafana" / "adpulse-dashboard.json",
    )
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        print("Missing monitoring files:")
        print("\n".join(missing))
        return 1

    json.loads((ROOT / "monitoring" / "grafana" / "adpulse-dashboard.json").read_text(encoding="utf-8"))
    print("Monitoring configuration validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
