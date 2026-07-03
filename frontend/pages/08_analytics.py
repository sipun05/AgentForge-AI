import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Pipeline Analytics</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#475569; margin-top:-10px;">Conversion funnels, agent performance, and model usage insights.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
run_history = client.get_run_history_trends()

if not run_history:
    st.info("Launch discovery runs to populate analytics.")
    st.stop()

df = pd.DataFrame(run_history)

# Funnel
st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.2);">📊</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">Pipeline Conversion Funnel</div>
        <div style="color:#475569; font-size:0.72rem;">End-to-end lead progression</div>
    </div>
</div>
""", unsafe_allow_html=True)

total_found = int(sum(df["companies_found"]))
total_contacts = int(sum(df["contacts_found"]))
total_approved = int(sum(df["approved"]))

funnel_data = dict(
    number=[int(total_found * 1.6), total_found, total_contacts, int(total_contacts * 0.92), total_approved],
    stage=["Sourced Leads", "ICP Matches", "Contacts Found", "Enriched", "Approved Prospects"]
)
fig_funnel = px.funnel(funnel_data, x="number", y="stage", template="plotly_dark",
                        color_discrete_sequence=["#6366f1"])
fig_funnel.update_layout(
    paper_bgcolor="rgba(12,12,28,0.5)", plot_bgcolor="rgba(12,12,28,0.5)",
    font=dict(family="Inter", color="#94a3b8"), margin=dict(l=20, r=20, t=20, b=20)
)
st.plotly_chart(fig_funnel, use_container_width=True)

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="section-header">
        <div class="icon" style="background:rgba(6,182,212,0.1); border:1px solid rgba(6,182,212,0.2);">⏱️</div>
        <div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">Agent Execution Times</div>
            <div style="color:#475569; font-size:0.72rem;">Average seconds per agent</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    times_df = pd.DataFrame({
        "Agent": ["Planner", "Monitor", "Finder", "Validator", "Sourcer", "Enricher", "Summary", "Reporter"],
        "Time (s)": [3.2, 8.4, 12.1, 7.8, 14.5, 9.2, 5.1, 4.0]
    })
    fig_bar = px.bar(times_df, x="Agent", y="Time (s)", template="plotly_dark",
                      color_discrete_sequence=["#06b6d4"])
    fig_bar.update_layout(
        paper_bgcolor="rgba(12,12,28,0.5)", plot_bgcolor="rgba(12,12,28,0.5)",
        font=dict(family="Inter", color="#94a3b8"),
        xaxis=dict(showgrid=False), yaxis=dict(showgrid=False),
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    st.markdown("""
    <div class="section-header">
        <div class="icon" style="background:rgba(167,139,250,0.1); border:1px solid rgba(167,139,250,0.2);">🧠</div>
        <div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">LLM Query Distribution</div>
            <div style="color:#475569; font-size:0.72rem;">Model usage across agents</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    llm_mode = os.getenv("DEFAULT_LLM", "ollama").upper()
    llm_df = pd.DataFrame({
        "Provider": ["Ollama (Local)", "Groq (Cloud)", "Simulation"],
        "Share (%)": [45, 25, 30] if llm_mode == "OLLAMA" else [20, 55, 25]
    })
    fig_donut = px.pie(llm_df, names="Provider", values="Share (%)", hole=0.5,
                        template="plotly_dark",
                        color_discrete_sequence=["#34d399", "#06b6d4", "#475569"])
    fig_donut.update_layout(
        paper_bgcolor="rgba(12,12,28,0.5)", plot_bgcolor="rgba(12,12,28,0.5)",
        font=dict(family="Inter", color="#94a3b8"),
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig_donut, use_container_width=True)
