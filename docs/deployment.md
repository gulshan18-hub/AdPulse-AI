# Deployment

## Local Prerequisites

- Python 3.12
- Docker Desktop with Compose
- Java 17 or Java 11 for local PySpark compatibility
- 8 GB RAM minimum for a reduced local stack

## Environment

Copy `.env.example` to `.env` and replace development placeholders before starting infrastructure. Never commit `.env` or real credentials.

## Validation Command

```powershell
python -m pytest tests/unit/test_phase1.py -v
```

The complete Docker Compose stack is implemented in Phase 11 after service modules exist.
