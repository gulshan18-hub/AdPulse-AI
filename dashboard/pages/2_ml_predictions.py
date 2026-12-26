"""Machine learning prediction Streamlit page."""

try:
    import streamlit as st
except ImportError as exc:
    raise RuntimeError("Streamlit is required to run dashboard pages") from exc

st.set_page_config(page_title="ML Predictions", layout="wide")
st.title("CTR and Conversion Predictions")
st.info("Prediction controls are available after a versioned model is trained and registered.")
