import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import streamlit as st
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Lead Review & Approval</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#475569; margin-top:-10px;">Human-in-the-loop review deck — approve, reject, or export qualified prospects.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
runs = client.get_runs()

if not runs:
    st.info("No discovery runs to review. Launch one from the ICP Config page.")
    st.stop()

run_ids = [r["id"] for r in runs]

# Pre-select the current run if set from Live Monitor redirect
default_idx = 0
if "current_run_id" in st.session_state:
    try:
        default_idx = run_ids.index(st.session_state.current_run_id)
    except ValueError:
        pass

selected_run = st.selectbox("Select Run", run_ids, index=default_idx)
prospects = client.get_prospects(selected_run)

if not prospects:
    st.info("No prospects found for this run. The agents may still be working — check the Live Monitor.")
    if st.button("↩ Go to Live Monitor"):
        st.switch_page("pages/05_live_monitor.py")
    st.stop()

# Summary strip
approved_count = len([p for p in prospects if p.get("status", "").lower() == "approved"])
pending_count = len([p for p in prospects if p.get("status", "").lower() in ("pending", "")])
rejected_count = len([p for p in prospects if p.get("status", "").lower() == "rejected"])

st.markdown(f"""
<div class="glass-card" style="padding:16px 24px; margin-bottom:20px;">
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">
            {len(prospects)} Prospects &nbsp;
            <span style="color:#34d399; font-size:0.82rem;">({approved_count} approved)</span> &nbsp;
            <span style="color:#fbbf24; font-size:0.82rem;">({pending_count} pending)</span>
            {f'&nbsp;<span style="color:#f87171; font-size:0.82rem;">({rejected_count} rejected)</span>' if rejected_count else ''}
        </div>
        <div style="display:flex; gap:8px;">
            <span class="score-badge score-high">High Fit</span>
            <span class="score-badge score-mid">Moderate</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Bulk actions
col_approve_all, col_spacer = st.columns([1, 3])
with col_approve_all:
    if pending_count > 0:
        if st.button("✅ Approve All Pending"):
            for p in prospects:
                if p.get("status", "").lower() in ("pending", ""):
                    client.approve_prospect(p.get("id"))
            st.success(f"Approved all {pending_count} pending prospects!")
            st.rerun()

# Prospect cards
for idx, p in enumerate(prospects):
    comp = p.get("company", {})
    cont = p.get("contact", {})
    score = comp.get("icp_score", 0)
    score_class = "score-high" if score >= 80 else ("score-mid" if score >= 60 else "score-low")
    p_status = p.get("status", "").lower()
    status_class = "approved" if p_status == "approved" else ("rejected" if p_status == "rejected" else "")

    # Status indicator
    status_badge = ""
    if p_status == "approved":
        status_badge = '<span style="color:#34d399; font-size:0.72rem; font-weight:600;">✓ APPROVED</span>'
    elif p_status == "rejected":
        status_badge = '<span style="color:#f87171; font-size:0.72rem; font-weight:600;">✗ REJECTED</span>'

    st.markdown(f"""
    <div class="prospect-card {status_class}" style="animation-delay:{idx*0.1}s;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:16px;">
            <div>
                <div style="font-family:'Outfit'; font-weight:700; color:#f1f5f9; font-size:1.25rem;">{comp.get('name', 'Unknown')}</div>
                <div style="color:#64748b; font-size:0.8rem; margin-top:4px;">
                    {comp.get('industry', '')} &bull; {comp.get('hq_location', '')} &bull; {comp.get('employee_count', 0)} employees
                </div>
                {f'<div style="margin-top:6px;">{status_badge}</div>' if status_badge else ''}
            </div>
            <div class="score-badge {score_class}" style="animation:scaleIn 0.5s ease both; animation-delay:{idx*0.15 + 0.3}s;">
                {score}% match
            </div>
        </div>

        <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:16px;">
            <div style="background:rgba(99,102,241,0.04); border:1px solid rgba(99,102,241,0.08); border-radius:12px; padding:14px;">
                <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.15em; color:#818cf8; font-weight:600; margin-bottom:8px;">Contact</div>
                <div style="color:#e2e8f0; font-weight:500;">{cont.get('full_name', 'N/A')}</div>
                <div style="color:#94a3b8; font-size:0.78rem;">{cont.get('job_title', '')} &bull; {cont.get('seniority', '')}</div>
                <div style="color:#06b6d4; font-size:0.75rem; margin-top:4px;">{cont.get('email', '')}</div>
            </div>
            <div style="background:rgba(52,211,153,0.04); border:1px solid rgba(52,211,153,0.08); border-radius:12px; padding:14px;">
                <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.15em; color:#34d399; font-weight:600; margin-bottom:8px;">Funding Signal</div>
                <div style="color:#e2e8f0; font-weight:500;">{comp.get('funding_stage', 'N/A')}</div>
                <div style="color:#94a3b8; font-size:0.78rem;">${'{:,.0f}'.format(comp.get('funding_amount') or 0)} raised</div>
                <div style="color:#fbbf24; font-size:0.75rem; margin-top:4px;">{comp.get('trigger_type', '')}</div>
            </div>
        </div>

        <div style="background:rgba(12,12,28,0.4); border-radius:10px; padding:14px; margin-bottom:12px;">
            <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.15em; color:#a78bfa; font-weight:600; margin-bottom:6px;">AI Executive Summary</div>
            <div style="color:#94a3b8; font-size:0.82rem; line-height:1.5;">{p.get('executive_summary', 'N/A')}</div>
        </div>

        <div style="background:rgba(12,12,28,0.3); border-radius:10px; padding:12px;">
            <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.15em; color:#06b6d4; font-weight:600; margin-bottom:4px;">Outreach Angle</div>
            <div style="color:#94a3b8; font-size:0.8rem; font-style:italic;">{p.get('outreach_angle', 'N/A')}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Action buttons (only show for pending)
    if p_status not in ("approved", "rejected"):
        bc1, bc2, bc3 = st.columns([1, 1, 2])
        with bc1:
            if st.button("✅ Approve", key=f"approve_{p.get('id')}"):
                client.approve_prospect(p.get("id"))
                st.success(f"Approved {comp.get('name', '')}!")
                st.rerun()
        with bc2:
            if st.button("❌ Reject", key=f"reject_{p.get('id')}"):
                client.reject_prospect(p.get("id"))
                st.rerun()
