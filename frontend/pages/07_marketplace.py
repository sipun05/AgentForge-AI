import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import streamlit as st
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Plugin Marketplace</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#475569; margin-top:-10px;">Extend your workspace with pre-built connectors and agent templates.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
plugins = client.get_plugins()

# Category filter
categories = list(set(p.get("category", "other") for p in plugins))
cat_labels = {"export": "📤 Export", "notification": "🔔 Notifications", "search": "🔍 Search", "other": "📦 Other"}

st.markdown("""
<div style="display:flex; gap:8px; margin-bottom:24px; flex-wrap:wrap; animation:fadeIn 0.6s ease both;">
""" + "".join([f'<span style="font-size:0.72rem; color:#818cf8; background:rgba(99,102,241,0.06); padding:6px 14px; border-radius:20px; border:1px solid rgba(99,102,241,0.12);">{cat_labels.get(c, c)}</span>' for c in categories]) + """
</div>
""", unsafe_allow_html=True)

cols = st.columns(3)
for i, plugin in enumerate(plugins):
    col = cols[i % 3]
    stars = "⭐" * int(plugin.get("rating", 4))
    cat_icon = {"export": "📤", "notification": "🔔", "search": "🔍"}.get(plugin.get("category", ""), "📦")
    installed = plugin.get("is_published", False)
    status_badge = '<span style="font-size:0.65rem; color:#34d399; background:rgba(52,211,153,0.1); padding:3px 10px; border-radius:12px; border:1px solid rgba(52,211,153,0.15);">Installed</span>' if installed else '<span style="font-size:0.65rem; color:#64748b; background:rgba(30,41,59,0.3); padding:3px 10px; border-radius:12px;">Available</span>'

    with col:
        st.markdown(f"""
        <div class="plugin-card" style="animation-delay:{i*0.12}s;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:14px;">
                <div style="font-size:2rem; filter:drop-shadow(0 0 8px rgba(99,102,241,0.3)); animation:float 4s ease-in-out infinite; animation-delay:{i*0.5}s;">{cat_icon}</div>
                {status_badge}
            </div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem; margin-bottom:6px;">{plugin['name']}</div>
            <div style="color:#64748b; font-size:0.78rem; line-height:1.5; margin-bottom:14px; min-height:42px;">{plugin['description']}</div>
            <div style="display:flex; justify-content:space-between; align-items:center; padding-top:12px; border-top:1px solid rgba(30,41,59,0.2);">
                <div style="font-size:0.7rem; color:#475569;">by {plugin.get('author', 'Unknown')}</div>
                <div style="display:flex; align-items:center; gap:8px;">
                    <span style="font-size:0.7rem; color:#fbbf24;">{stars}</span>
                    <span style="font-size:0.65rem; color:#475569;">{plugin.get('downloads', 0)} installs</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if not installed:
            if st.button(f"Install {plugin['name']}", key=f"install_{plugin['id']}"):
                client.install_plugin(plugin["id"])
                st.success(f"{plugin['name']} installed!")
                st.rerun()
