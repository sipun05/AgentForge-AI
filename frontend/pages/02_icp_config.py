import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import streamlit as st
import time
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

# Initialize session state variables for natural language builder
if "icp_builder_name" not in st.session_state: st.session_state.icp_builder_name = ""
if "icp_builder_industries" not in st.session_state: st.session_state.icp_builder_industries = ""
if "icp_builder_funding" not in st.session_state: st.session_state.icp_builder_funding = ""
if "icp_builder_geo" not in st.session_state: st.session_state.icp_builder_geo = "United States"
if "icp_builder_personas" not in st.session_state: st.session_state.icp_builder_personas = ""
if "icp_builder_size_min" not in st.session_state: st.session_state.icp_builder_size_min = 50
if "icp_builder_size_max" not in st.session_state: st.session_state.icp_builder_size_max = 500
if "icp_builder_triggers" not in st.session_state: st.session_state.icp_builder_triggers = "Funding, Hiring"
if "icp_builder_tech" not in st.session_state: st.session_state.icp_builder_tech = ""
if "icp_builder_threshold" not in st.session_state: st.session_state.icp_builder_threshold = 60
if "icp_builder_clarifications" not in st.session_state: st.session_state.icp_builder_clarifications = []
if "icp_builder_answers" not in st.session_state: st.session_state.icp_builder_answers = {}

st.markdown('<h1 class="gradient-heading">Target ICP Configuration</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#475569; margin-top:-10px;">Define your Ideal Customer Profile to guide the AI agent discovery pipeline.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
icps = client.list_icps()

# Existing ICPs display
if icps:
    st.markdown("""
    <div class="section-header">
        <div class="icon" style="background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.2);">🎯</div>
        <div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Saved ICP Profiles</div>
            <div style="color:#475569; font-size:0.72rem;">Select an ICP to trigger agent discovery</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    for icp in icps:
        col_info, col_action = st.columns([3, 1])
        with col_info:
            industries = icp.get("industries", [])
            if isinstance(industries, list):
                industries = ", ".join(industries)
            st.markdown(f"""
            <div class="glass-card" style="padding:20px 24px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.1rem;">{icp['name']}</div>
                        <div style="color:#64748b; font-size:0.78rem; margin-top:4px;">{industries}</div>
                    </div>
                    <div class="score-badge score-high" style="font-size:0.7rem;">
                        Threshold: {icp.get('icp_score_threshold', 60)}%
                    </div>
                </div>
                <div style="display:flex; gap:20px; margin-top:12px; flex-wrap:wrap;">
                    <span style="font-size:0.72rem; color:#94a3b8;">👥 {icp.get('company_size_min', 50)}-{icp.get('company_size_max', 500)} employees</span>
                    <span style="font-size:0.72rem; color:#94a3b8;">📍 {', '.join(icp.get('geographies', ['US'])) if isinstance(icp.get('geographies'), list) else icp.get('geographies', 'US')}</span>
                    <span style="font-size:0.72rem; color:#94a3b8;">💰 {', '.join(icp.get('funding_stages', ['Series A'])) if isinstance(icp.get('funding_stages'), list) else icp.get('funding_stages', 'Series A')}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col_action:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if st.button(f"🚀 Launch Discovery", key=f"launch_{icp['id']}"):
                with st.spinner("Launching discovery agents..."):
                    run = client.start_run(icp["id"])
                    st.session_state.current_run_id = run["id"]
                    st.success(f"Discovery sprint launched! Run ID: {run['id']}")
                    time.sleep(1)
                    st.switch_page("pages/05_live_monitor.py")

st.markdown("---")

# Natural Language Section
st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.2);">✨</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">AI Natural Language ICP Builder</div>
        <div style="color:#475569; font-size:0.72rem;">Enter your targeting description in plain English, and the agents will extract criteria.</div>
    </div>
</div>
""", unsafe_allow_html=True)

nl_description = st.text_area(
    "Describe your Target ICP in a paragraph:",
    placeholder="e.g. Find me US SaaS companies with 100-300 employees that recently raised funding. I want to target CTOs and VPs of Engineering.",
    height=100
)

if st.button("🪄 Analyze and Pre-fill Criteria"):
    if nl_description:
        with st.spinner("Analyzing ICP with agents..."):
            parsed = client.parse_icp_description(nl_description)
            st.session_state.icp_builder_name = parsed.get("name", "Parsed ICP Profile")
            st.session_state.icp_builder_industries = parsed.get("industries", "")
            st.session_state.icp_builder_funding = parsed.get("funding_stages", "")
            st.session_state.icp_builder_geo = parsed.get("geography", "")
            st.session_state.icp_builder_personas = parsed.get("personas", "")
            st.session_state.icp_builder_size_min = parsed.get("min_size", 50)
            st.session_state.icp_builder_size_max = parsed.get("max_size", 500)
            st.session_state.icp_builder_triggers = parsed.get("triggers", "")
            st.session_state.icp_builder_tech = parsed.get("tech_stack", "")
            st.session_state.icp_builder_threshold = parsed.get("icp_score_threshold", 60)
            st.session_state.icp_builder_clarifications = parsed.get("clarifications", [])
            st.session_state.icp_builder_answers = {}
            st.success("Successfully parsed ICP parameters! Review or answer the questions below.")
            st.rerun()

# Clarifications display
if st.session_state.icp_builder_clarifications:
    st.markdown("""
    <div class="glass-card" style="padding:15px; border-left: 4px solid #10b981; margin-bottom: 20px;">
        <div style="font-family:'Outfit'; font-weight:600; color:#10b981; font-size:0.95rem;">🤔 Follow-up Questions from the Agent:</div>
        <p style="color:#94a3b8; font-size:0.75rem; margin-top:2px;">Help the agents fill in the blanks to optimize the search pipeline.</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        all_answered = True
        for i, q in enumerate(st.session_state.icp_builder_clarifications):
            ans = st.text_input(q, key=f"q_ans_{i}", placeholder="Your answer here...")
            if ans:
                st.session_state.icp_builder_answers[q] = ans
            else:
                all_answered = False
        
        if st.button("Submit Answers & Update Config"):
            answers_text = ". ".join([f"{q}: {a}" for q, a in st.session_state.icp_builder_answers.items()])
            combined_text = f"{nl_description}. {answers_text}"
            with st.spinner("Refining settings with new answers..."):
                parsed = client.parse_icp_description(combined_text)
                st.session_state.icp_builder_name = parsed.get("name", st.session_state.icp_builder_name)
                st.session_state.icp_builder_industries = parsed.get("industries", st.session_state.icp_builder_industries)
                st.session_state.icp_builder_funding = parsed.get("funding_stages", st.session_state.icp_builder_funding)
                st.session_state.icp_builder_geo = parsed.get("geography", st.session_state.icp_builder_geo)
                st.session_state.icp_builder_personas = parsed.get("personas", st.session_state.icp_builder_personas)
                st.session_state.icp_builder_size_min = parsed.get("min_size", st.session_state.icp_builder_size_min)
                st.session_state.icp_builder_size_max = parsed.get("max_size", st.session_state.icp_builder_size_max)
                st.session_state.icp_builder_triggers = parsed.get("triggers", st.session_state.icp_builder_triggers)
                st.session_state.icp_builder_tech = parsed.get("tech_stack", st.session_state.icp_builder_tech)
                st.session_state.icp_builder_clarifications = parsed.get("clarifications", [])
                st.success("Configuration updated successfully!")
                st.rerun()

st.markdown("---")

# Create new ICP form
st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(6,182,212,0.1); border:1px solid rgba(6,182,212,0.2);">➕</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Create/Review ICP Profile</div>
        <div style="color:#475569; font-size:0.72rem;">Define targeting criteria for your next agent run</div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.form("icp_form"):
    name = st.text_input("Profile Name", value=st.session_state.icp_builder_name, placeholder="e.g. B2B SaaS HR Tools Series A")

    c1, c2 = st.columns(2)
    with c1:
        industries = st.text_input("Target Industries", value=st.session_state.icp_builder_industries, placeholder="SaaS, DevOps, FinTech")
        funding = st.text_input("Funding Stages", value=st.session_state.icp_builder_funding, placeholder="Series A, Series B")
        geo = st.text_input("Target Geographies", value=st.session_state.icp_builder_geo, placeholder="US, UK, Canada")
        personas = st.text_input("Decision Maker Personas", value=st.session_state.icp_builder_personas, placeholder="VP HR, CTO, Head of Eng")
    with c2:
        size_min = st.number_input("Min Employees", value=st.session_state.icp_builder_size_min, min_value=1)
        size_max = st.number_input("Max Employees", value=st.session_state.icp_builder_size_max, min_value=1)
        triggers = st.text_input("Signal Triggers", value=st.session_state.icp_builder_triggers, placeholder="Funding, Hiring Surges, Product Launch")
        tech = st.text_input("Tech Stack Keywords", value=st.session_state.icp_builder_tech, placeholder="React, Python, AWS, Kubernetes")

    threshold = st.slider("ICP Match Score Threshold", min_value=0, max_value=100, value=st.session_state.icp_builder_threshold, help="Minimum match score to qualify a company")

    submitted = st.form_submit_button("Save ICP Profile")
    if submitted and name:
        payload = {
            "name": name,
            "industries": industries,
            "company_size_min": size_min,
            "company_size_max": size_max,
            "funding_stages": funding,
            "geographies": geo,
            "trigger_types": triggers,
            "target_personas": personas,
            "tech_stack": tech,
            "icp_score_threshold": threshold,
        }
        result = client.create_icp(payload)
        st.success(f"ICP Profile '{name}' saved successfully!")
        st.rerun()
