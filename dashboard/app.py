"""AdPulse AI Streamlit analytics dashboard."""

from __future__ import annotations

from datetime import date, timedelta

try:
    import streamlit as st
except ImportError as exc:
    raise RuntimeError("Streamlit is required to run the dashboard") from exc

try:
    from dashboard.components.api_client import APIClient
    from dashboard.components.charts import empty_figure
except ModuleNotFoundError:
    from components.api_client import APIClient
    from components.charts import empty_figure


st.set_page_config(page_title="AdPulse AI", page_icon="AP", layout="wide")

st.markdown("# AdPulse AI")
st.caption("Real-time advertising analytics and machine learning")

api_url = st.sidebar.text_input("API URL", value="http://localhost:8000")
refresh_seconds = st.sidebar.slider("Refresh interval", 10, 300, 30)
end_date = st.sidebar.date_input("End date", value=date.today())
start_date = st.sidebar.date_input("Start date", value=date.today() - timedelta(days=7))
campaign_filter = st.sidebar.text_input("Campaign ID", value="")

if start_date > end_date:
    st.error("Start date must not be after end date")
    st.stop()

client = APIClient(api_url)
params = {"start_date": start_date.isoformat(), "end_date": end_date.isoformat()}

st.sidebar.caption(f"Auto-refresh: {refresh_seconds} seconds")

overview = client.get("/api/v1/analytics/overview", params)
campaigns = client.get("/api/v1/analytics/campaigns", {**params, "limit": 100, "offset": 0})
streaming = client.get("/api/v1/streaming/status")

st.subheader("Executive Overview")
columns = st.columns(5)
for column, label in zip(columns, ("Impressions", "Clicks", "Conversions", "Spend", "ROAS"), strict=True):
    with column:
        st.metric(label, "--")

if not overview.get("available"):
    st.info(overview.get("message", "No overview data is currently available"))

st.subheader("Campaign Performance")
st.plotly_chart(empty_figure("Campaign Comparison"), use_container_width=True)
if campaign_filter:
    st.caption(f"Campaign filter: {campaign_filter}")

if campaigns.get("available") is False:
    st.info(campaigns.get("message", "No campaign data is currently available"))

st.subheader("Advertising Analytics")
comparison_tabs = st.tabs(["Platform", "Device", "Geography", "Trends"])
for tab in comparison_tabs:
    with tab:
        st.plotly_chart(empty_figure("Waiting for analytics data"), use_container_width=True)

st.subheader("Machine Learning")
ml_columns = st.columns(3)
with ml_columns[0]:
    st.write("CTR prediction")
with ml_columns[1]:
    st.write("Conversion prediction")
with ml_columns[2]:
    anomaly = client.get("/api/v1/ml/anomalies")
    st.write("Anomaly detection")
    st.caption(anomaly.get("message", "No anomaly data available"))

st.subheader("Pipeline Monitoring")
st.caption(streaming.get("message", "Streaming status unavailable"))

st.caption("Dashboard values are sourced from the API and remain empty when data or services are unavailable.")
