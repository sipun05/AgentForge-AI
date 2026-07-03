import streamlit as st
import os
from frontend.utils.api_client import APIClient

def init_session():
    """Initializes global session states for the API client, authorization, and active job runs."""
    if "api_client" not in st.session_state:
        st.session_state.api_client = APIClient()
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "current_run_id" not in st.session_state:
        st.session_state.current_run_id = None

def load_theme_css():
    """Reads and injects the Cyber Dark theme.css style layout."""
    # Resolve path relative to current file
    base_dir = os.path.dirname(os.path.dirname(__file__))
    css_path = os.path.join(base_dir, "styles", "theme.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Debug helper
        print(f"[THEME WARNING] CSS path not resolved: {css_path}")
