import streamlit as st

from incident_intelligence.config import settings


st.set_page_config(
    page_title=settings.app_name,
    page_icon="🚨",
    layout="wide",
)

st.title("🚨 Incident Intelligence")

st.caption(
    "AI-powered application incident investigation"
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Events", "—")

with col2:
    st.metric("Error Rate", "—")

with col3:
    st.metric("Active Incidents", "—")

st.info(
    "Upload application logs to begin your investigation."
)

api_key_configured = (
    settings.openai_api_key is not None
    and bool(settings.openai_api_key.get_secret_value().strip())
)

with st.sidebar:
    st.subheader("Application Settings")

    st.write(f"Environment: {settings.environment}")
    st.write(f"Model: {settings.openai_model}")
    st.write(
        f"OpenAI API: {'Configured' if api_key_configured else 'Not configured'}"
    )
