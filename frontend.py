import os

import httpx
import streamlit as st

st.set_page_config(page_title="GitHub Career Agent")
st.title("GitHub Career Agent")

api_url = os.getenv("CAREER_AGENT_API_URL", "http://localhost:8000").rstrip("/")

if st.button("Check API status"):
    try:
        response = httpx.get(f"{api_url}/health", timeout=3)
        response.raise_for_status()
    except httpx.HTTPError:
        st.error("The API did not respond successfully. Check that it is running.")
    else:
        st.success("The API is reachable.")
