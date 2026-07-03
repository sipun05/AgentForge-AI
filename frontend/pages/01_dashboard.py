import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd
import plotly.express as px
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page before accessing this tab.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Executive Dashboard</h1>', unsafe_allow_html=True)
st.markdown("""
<p style="color:#64748b; margin-top:-10px; font-size:0.88rem;">
    Real-time summary of B2B lead discovery runs, SDR approval metrics, and AI workflow recommendations.
</p>
""", unsafe_allow_html=True)

client = st.session_state.api_client
analytics = client.get_dashboard_analytics()

# KPI Row
c1, c2, c3, c4, c5 = st.columns(5)
kpis = [
    (c1, analytics["total_runs"], "Total Runs", "🚀", "#a5b4fc"),
    (c2, analytics["companies_sourced"], "Companies", "🏢", "#67e8f9"),
    (c3, analytics["contacts_enriched"], "Contacts", "👤", "#c4b5fd"),
    (c4, f'{analytics["approval_rate"]}%', "Approval Rate", "📈", "#6ee7b7"),
    (c5, f'{analytics["avg_icp_score"]}%', "Avg ICP Score", "🎯", "#fde68a"),
]
for col, val, label, icon, accent in kpis:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div>
                    <div class="kpi-value" style="font-size:2rem; background:linear-gradient(135deg,{accent},#f1f5f9);
                                -webkit-background-clip:text; -webkit-text-fill-color:transparent;">{val}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                <div style="font-size:1.4rem; opacity:0.15;">{icon}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# Chart Row
run_history = client.get_run_history_trends()
if run_history:
    df = pd.DataFrame(run_history)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<h3 style='color:#e8ecf4; font-family:Outfit;'>Discovery Sprint Trends</h3>", unsafe_allow_html=True)
        fig1 = px.line(
            df, x="run_label", y=["companies_found", "contacts_found", "approved"],
            labels={"value": "Count", "variable": "Metric"},
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#a5b4fc", "#67e8f9", "#6ee7b7"]
        )
        fig1.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False, color="rgba(255,255,255,0.35)"),
            yaxis=dict(showgrid=False, color="rgba(255,255,255,0.35)"),
            font=dict(family="Plus Jakarta Sans", color="rgba(255,255,255,0.6)"),
            legend=dict(orientation="h", y=-0.15, font=dict(color="rgba(255,255,255,0.5)"))
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.markdown("<h3 style='color:#e8ecf4; font-family:Outfit;'>ICP Score Distribution</h3>", unsafe_allow_html=True)
        dist_df = pd.DataFrame({
            "Segment": ["High Fit (>80)", "Moderate (60-80)", "Low Fit (<60)"],
            "Count": [18, 12, 5]
        })
        fig2 = px.pie(
            dist_df, names="Segment", values="Count",
            color_discrete_sequence=["#6ee7b7", "#fde68a", "#fca5a5"],
            hole=0.45, template="plotly_dark"
        )
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Plus Jakarta Sans", color="rgba(226,232,240,0.8)"),
            legend=dict(font=dict(color="rgba(226,232,240,0.6)"))
        )
        st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# Recent Runs
st.markdown("<h3 style='color:#e8ecf4; font-family:Outfit;'>Recent Discovery Runs</h3>", unsafe_allow_html=True)
runs = client.get_runs()
if runs:
    for r in runs[:5]:
        status_color = {"complete": "#34d399", "running": "#06b6d4", "awaiting_review": "#fbbf24", "failed": "#f87171"}.get(r.get("status", ""), "#94a3b8")
        st.markdown(f"""
        <div class="agent-card" style="justify-content:space-between;">
            <div style="display:flex; align-items:center; gap:12px;">
                <div style="width:8px; height:8px; border-radius:50%; background:{status_color}; box-shadow:0 0 6px {status_color};"></div>
                <span style="font-family:'JetBrains Mono'; font-size:0.82rem; color:#e2e8f0;">{r.get('id', 'N/A')}</span>
            </div>
            <div style="display:flex; gap:24px; align-items:center;">
                <span style="font-size:0.75rem; color:#94a3b8;">Companies: <strong style="color:#f1f5f9;">{r.get('companies_found', 0)}</strong></span>
                <span style="font-size:0.75rem; color:#94a3b8;">Contacts: <strong style="color:#f1f5f9;">{r.get('contacts_found', 0)}</strong></span>
                <span style="font-size:0.72rem; color:{status_color}; font-weight:600; text-transform:uppercase; letter-spacing:0.1em;">{r.get('status', 'unknown')}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("No runs found. Configure an ICP and launch your first discovery sprint!")
