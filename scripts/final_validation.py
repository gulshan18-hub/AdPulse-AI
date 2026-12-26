"""Run local source validators and report actual status."""

from __future__ import annotations

import subprocess
import sys


COMMANDS = (
    [sys.executable, "scripts/validate_phase1.py"],
    [sys.executable, "scripts/validate_compose.py"],
    [sys.executable, "scripts/validate_monitoring.py"],
    [sys.executable, "-m", "compileall", "-q", "api", "airflow", "dashboard", "data-lake", "database", "kafka", "ml", "monitoring", "spark"],
)


def main() -> int:
    failures = 0
    for command in COMMANDS:
        completed = subprocess.run(command, check=False)
        if completed.returncode != 0:
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
