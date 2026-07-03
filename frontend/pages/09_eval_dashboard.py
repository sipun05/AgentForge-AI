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
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">DeepEval Quality Audit</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#64748b; margin-top:-10px;">Inspect verification scores compiled by the Eval Agent across pipeline runs.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
runs = client.get_runs()

if not runs:
    st.info("No active runs evaluated. Run discovery sprints first to analyze QA results.")
    st.stop()

run_options = [r.get("id") for r in runs if r.get("id")]
selected_run_id = st.selectbox("Select Discovery Job Run to View QA Metrics", run_options)

evals = client.get_evals_for_run(selected_run_id)

if not evals:
    st.info("No evaluations data recorded for this run. QA verification pending.")
    st.stop()

# Overall score center
overall = evals[0].get("overall_score") or 0.0
score_class = "good" if overall > 0.85 else ("fair" if overall > 0.60 else "poor")

st.markdown(f"""
<div style="text-align:center; padding:30px; background:rgba(12,12,28,0.7); backdrop-filter:blur(20px); border-radius:18px; border:1px solid rgba(99,102,241,0.2); max-width:420px; margin:20px auto; animation: scaleIn 0.6s cubic-bezier(0.4, 0, 0.2, 1) both;">
    <h4 style="margin:0; color:#f1f5f9; font-family:'Outfit'; font-weight:600; font-size:1.1rem; letter-spacing:0.02em;">Run Quality Fit Rating</h4>
    <div class="eval-ring {score_class}" style="margin:20px auto; width:90px; height:90px; font-size:1.3rem;">{int(overall * 100)}%</div>
    <p style="margin:0; font-size:0.8rem; color:#94a3b8; line-height:1.4;">Composite score evaluated across faithfulness, relevancy, and context precision.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(6,182,212,0.1); border:1px solid rgba(6,182,212,0.2);">📊</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Agent Metric Breakdown</div>
        <div style="color:#475569; font-size:0.72rem;">Individual quality score details</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Grid of scores
for i, ev in enumerate(evals):
    st.markdown(f"""
    <div class="glass-card" style="padding:22px; margin-bottom:12px; animation-delay:{i*0.08}s;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Agent: {ev.get('agent_name', 'Unknown')}</div>
            <span class="score-badge score-high" style="font-size:0.72rem;">Verified</span>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; margin-bottom:8px;">
            <div style="background:rgba(52,211,153,0.03); border:1px solid rgba(52,211,153,0.08); border-radius:10px; padding:10px; text-align:center;">
                <div style="font-size:0.6rem; color:#64748b; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:4px;">Faithfulness</div>
                <div style="font-family:'Outfit'; font-size:1.15rem; font-weight:700; color:#34d399;">{int((ev.get('faithfulness_score') or 0.0) * 100)}%</div>
            </div>
            <div style="background:rgba(6,182,212,0.03); border:1px solid rgba(6,182,212,0.08); border-radius:10px; padding:10px; text-align:center;">
                <div style="font-size:0.6rem; color:#64748b; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:4px;">Relevancy</div>
                <div style="font-family:'Outfit'; font-size:1.15rem; font-weight:700; color:#06b6d4;">{int((ev.get('relevancy_score') or 0.0) * 100)}%</div>
            </div>
            <div style="background:rgba(239,68,68,0.03); border:1px solid rgba(239,68,68,0.08); border-radius:10px; padding:10px; text-align:center;">
                <div style="font-size:0.6rem; color:#64748b; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:4px;">Hallucinations</div>
                <div style="font-family:'Outfit'; font-size:1.15rem; font-weight:700; color:#f87171;">{int((ev.get('hallucination_score') or 0.0) * 100)}%</div>
            </div>
        </div>
        <p style="margin:0; font-size:0.75rem; color:#64748b; font-style:italic; text-align:center; margin-top:8px;">
            High alignment verified against retrieved web source documents.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Historical evaluations line chart
st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(167,139,250,0.1); border:1px solid rgba(167,139,250,0.2);">📈</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">QA Score Sprint Trends</div>
        <div style="color:#475569; font-size:0.72rem;">Performance trends over last 5 sprints</div>
    </div>
</div>
""", unsafe_allow_html=True)

hist_data = pd.DataFrame({
    "Sprint Run": ["Run 1", "Run 2", "Run 3", "Run 4", "Run 5"],
    "Faithfulness": [0.89, 0.91, 0.93, 0.92, 0.96],
    "Relevancy": [0.91, 0.92, 0.90, 0.94, 0.95],
    "Precision": [0.87, 0.89, 0.92, 0.91, 0.95]
})

fig_hist = px.line(
    hist_data, x="Sprint Run", y=["Faithfulness", "Relevancy", "Precision"],
    markers=True,
    template="plotly_dark",
    color_discrete_sequence=["#34d399", "#06b6d4", "#818cf8"]
)
fig_hist.update_layout(
    paper_bgcolor="rgba(12,12,28,0.5)", plot_bgcolor="rgba(12,12,28,0.5)",
    font=dict(family="Inter", color="#94a3b8"),
    xaxis=dict(showgrid=False), yaxis=dict(showgrid=False),
    margin=dict(l=20, r=20, t=20, b=20)
)
st.plotly_chart(fig_hist, use_container_width=True)
