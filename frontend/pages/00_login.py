import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

st.markdown('<h1 class="gradient-heading">Authentication Workspace</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#64748b; margin-top:-10px;">Manage active login sessions and verify backend authorization keys.</p>', unsafe_allow_html=True)

if st.session_state.authenticated:
    st.markdown(f"""
    <div class="glass-card" style="max-width:500px; margin:20px 0; padding:30px; animation:scaleIn 0.5s ease both;">
        <div style="display:flex; align-items:center; gap:16px; margin-bottom:16px;">
            <div style="width:48px; height:48px; border-radius:50%; background:linear-gradient(135deg, #6366f1, #06b6d4); display:flex; align-items:center; justify-content:center; font-size:1.4rem;">
                👤
            </div>
            <div>
                <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.15rem;">Active Session Profile</div>
                <div style="color:#64748b; font-size:0.8rem; margin-top:2px;">Role: Admin / SDR User</div>
            </div>
        </div>
        <div style="background:rgba(12,12,28,0.4); border-radius:10px; padding:12px; margin-bottom:20px;">
            <div style="font-size:0.6rem; color:#475569; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:4px;">Authorized Email</div>
            <div style="font-family:'JetBrains Mono'; font-size:0.88rem; color:#e2e8f0;">{st.session_state.get('user_email')}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("Terminate Session"):
            st.session_state.authenticated = False
            st.session_state.user_email = None
            st.success("Session terminated successfully.")
            st.rerun()
else:
    st.warning("No active session found. Go to the home dashboard page and authenticate.")
