import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import streamlit as st
import time
from datetime import datetime
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Live Agent Monitor</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#475569; margin-top:-10px;">Real-time execution trace of the multi-agent discovery pipeline.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
runs = client.get_runs()

if not runs:
    st.markdown("""
    <div class="glass-card" style="text-align:center; padding:60px 40px;">
        <div style="font-size:3rem; margin-bottom:16px; animation:float 3s ease-in-out infinite;">🛸</div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.2rem;">No Active Runs</div>
        <div style="color:#475569; font-size:0.85rem; margin-top:8px;">Configure an ICP and launch a discovery sprint to see agents in action.</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

run_ids = [r.get("id") for r in runs if r.get("id")]
selected_run = st.selectbox("Select Discovery Run", run_ids, label_visibility="collapsed")
run_status = client.get_run_status(selected_run)

# Status banner
status = run_status.get("status", "unknown").lower()
status_config = {
    "running": ("#06b6d4", "EXECUTING", "pulse-cyan 2s infinite"),
    "awaiting_review": ("#fbbf24", "AWAITING REVIEW", "glowPulse 3s infinite"),
    "completed": ("#34d399", "COMPLETE", "pulse-green 3s infinite"),
    "complete": ("#34d399", "COMPLETE", "pulse-green 3s infinite"),
    "failed": ("#f87171", "FAILED", "none"),
    "pending": ("#94a3b8", "PENDING", "none"),
}
s_color, s_label, s_anim = status_config.get(status, ("#94a3b8", "UNKNOWN", "none"))

st.markdown(f"""
<div class="glass-card" style="padding:20px 28px; animation: slideInDown 0.6s ease-out both, {s_anim};">
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <div style="display:flex; align-items:center; gap:14px;">
            <div style="width:12px; height:12px; border-radius:50%; background:{s_color}; box-shadow:0 0 12px {s_color};"></div>
            <div>
                <div style="font-family:'JetBrains Mono'; font-size:0.82rem; color:#e2e8f0;">Run #{selected_run}</div>
                <div style="font-size:0.65rem; color:#475569; text-transform:uppercase; letter-spacing:0.15em; margin-top:2px;">{s_label}</div>
            </div>
        </div>
        <div style="display:flex; gap:28px; align-items:center;">
            <div style="text-align:center;">
                <div style="font-family:'Outfit'; font-size:1.3rem; font-weight:700; color:#f1f5f9;">{run_status.get('companies_found', 0)}</div>
                <div style="font-size:0.6rem; color:#475569; text-transform:uppercase; letter-spacing:0.15em;">Companies</div>
            </div>
            <div style="text-align:center;">
                <div style="font-family:'Outfit'; font-size:1.3rem; font-weight:700; color:#f1f5f9;">{run_status.get('contacts_found', 0)}</div>
                <div style="font-size:0.6rem; color:#475569; text-transform:uppercase; letter-spacing:0.15em;">Contacts</div>
            </div>
            <div style="text-align:center;">
                <div style="font-family:'Outfit'; font-size:1.3rem; font-weight:700; color:#34d399;">{run_status.get('prospects_approved', 0)}</div>
                <div style="font-size:0.6rem; color:#475569; text-transform:uppercase; letter-spacing:0.15em;">Approved</div>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Progress bar
progress = run_status.get("progress", 0)
if progress > 0:
    bar_color = "#06b6d4" if status == "running" else "#34d399"
    st.markdown(f"""
    <div style="background:rgba(15,23,42,0.6); border-radius:8px; height:6px; margin:12px 0 20px 0; overflow:hidden;">
        <div style="width:{progress}%; height:100%; background:linear-gradient(90deg, {bar_color}, #818cf8);
                    border-radius:8px; transition:width 0.8s ease;"></div>
    </div>
    <div style="text-align:right; font-size:0.7rem; color:#475569; margin-top:-16px; margin-bottom:12px;">
        {progress}% complete
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Agent pipeline visualization
# Ordered list of agents as they execute in the pipeline
agents_pipeline = [
    ("🧠", "Planner Agent", "Orchestration & strategy"),
    ("📡", "Web Monitor Agent", "Signal detection"),
    ("🏢", "Company Finder Agent", "ICP matching"),
    ("✅", "Company Validator Agent", "Domain verification"),
    ("👤", "Contact Finder Agent", "Decision maker sourcing"),
    ("📧", "Contact Enricher Agent", "Email verification"),
    ("📝", "Summary Agent", "Copy personalization"),
    ("🔍", "Eval Agent", "QA scoring"),
]

# Fetch logs to determine which agents have completed work
logs = client.get_run_logs(selected_run)
logged_agents = set()
for log in logs:
    agent = log.get("agent_name", "")
    logged_agents.add(agent.lower())

# Determine the current (last active) agent from logs
current_agent_name = ""
if logs:
    current_agent_name = logs[-1].get("agent_name", "")

st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(6,182,212,0.1); border:1px solid rgba(6,182,212,0.2);">⚡</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">Agent Pipeline</div>
        <div style="color:#475569; font-size:0.72rem;">Sequential execution trace</div>
    </div>
</div>
""", unsafe_allow_html=True)

is_done = status in ("awaiting_review", "complete", "completed", "failed")

for i, (icon, name, desc) in enumerate(agents_pipeline):
    # Check if this agent has appeared in logs
    agent_appeared = any(name.lower().split()[0] in la for la in logged_agents)
    
    # Check if this is the currently active agent (last log entry)
    is_current = (not is_done) and current_agent_name and name.lower().startswith(current_agent_name.lower().split()[0][:6])
    
    # Determine card state
    if is_done and agent_appeared:
        card_class = "complete"
        dot_color = "#34d399"
        name_color = "#e2e8f0"
        icon_filter = "none"
    elif is_current:
        card_class = "running"
        dot_color = "#06b6d4"
        name_color = "#e2e8f0"
        icon_filter = "none"
    elif agent_appeared:
        card_class = "complete"
        dot_color = "#34d399"
        name_color = "#e2e8f0"
        icon_filter = "none"
    else:
        card_class = "pending"
        dot_color = "#1e293b"
        name_color = "#475569"
        icon_filter = "grayscale(1) opacity(0.4)"

    st.markdown(f"""
    <div class="agent-card {card_class}" style="animation-delay:{i*0.08}s;">
        <div style="font-size:1.4rem; filter:{icon_filter};">{icon}</div>
        <div style="flex:1;">
            <div style="font-family:'Outfit'; font-weight:600; color:{name_color}; font-size:0.92rem;">{name}</div>
            <div style="color:#475569; font-size:0.7rem;">{desc}</div>
        </div>
        <div style="width:8px; height:8px; border-radius:50%; background:{dot_color}; box-shadow:0 0 8px {dot_color};
                    {'animation:pulse-dot 1.5s infinite;' if is_current else ''}"></div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Live log feed
st.markdown("""
<div class="section-header">
    <div class="icon" style="background:rgba(167,139,250,0.1); border:1px solid rgba(167,139,250,0.2);">📋</div>
    <div>
        <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9;">Execution Log Feed</div>
        <div style="color:#475569; font-size:0.72rem;">Real-time agent activity trace</div>
    </div>
</div>
""", unsafe_allow_html=True)

for i, log in enumerate(logs):
    agent = log.get("agent_name", "System")
    msg = log.get("log_message", "")
    ts = (log.get("created_at") or "")[:19].replace("T", " ")
    log_class = "success" if "complete" in msg.lower() or "verified" in msg.lower() or "success" in msg.lower() else "info"

    st.markdown(f"""
    <div class="log-entry {log_class}" style="animation-delay:{i*0.06}s;">
        <span style="color:#818cf8; font-weight:600;">[{agent}]</span>
        <span style="color:#94a3b8;"> {msg}</span>
        <span style="float:right; color:#334155; font-size:0.65rem;">{ts}</span>
    </div>
    """, unsafe_allow_html=True)

# Auto-refresh while run is active
if status == "running":
    time.sleep(3)
    st.rerun()
elif status in ("awaiting_review", "completed"):
    # Show a button to jump directly to review page
    st.markdown("<br>", unsafe_allow_html=True)
    st.success("🎉 Discovery pipeline complete! Prospects are ready for review.")
    if st.button("📋 Go to Prospect Review"):
        st.switch_page("pages/06_review.py")
