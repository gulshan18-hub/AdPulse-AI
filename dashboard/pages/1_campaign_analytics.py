"""Campaign analytics Streamlit page."""

try:
    import streamlit as st
except ImportError as exc:
    raise RuntimeError("Streamlit is required to run dashboard pages") from exc

st.set_page_config(page_title="Campaign Analytics", layout="wide")
st.title("Real-Time Campaign Analytics")
st.info("Campaign analytics data is available once the API and ClickHouse are connected.")
