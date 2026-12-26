# Streamlit Dashboard

## Running

```powershell
& .\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501
```

The dashboard reads `http://localhost:8000` by default. The API URL can be changed in the sidebar.

## Filters

- Start date
- End date
- Campaign ID
- API refresh interval

## Sections

- Executive overview KPI cards
- Campaign performance chart
- Platform, device, geography, and trend tabs
- CTR and conversion prediction states
- Anomaly alerts
- Pipeline monitoring status

## Empty States

The dashboard intentionally does not fabricate sample values. Charts and KPI cards remain empty until live API responses contain data.
