import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Agent Configuration Workshop</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#64748b; margin-top:-10px;">Tune agent roles, core objectives, backstories, and LLM routes.</p>', unsafe_allow_html=True)

client = st.session_state.api_client
agents = client.get_agent_configs()

# Select agent to edit
agent_names = [a["name"] for a in agents]
selected_agent_name = st.selectbox("Select Agent to Edit Goal & Backstory", agent_names)
selected_agent = next((a for a in agents if a["name"] == selected_agent_name), agents[0])

st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(f"""
    <div class="section-header">
        <div class="icon" style="background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.2);">🛠️</div>
        <div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Modify Agent: {selected_agent_name}</div>
            <div style="color:#475569; font-size:0.72rem;">Adjust intelligence profiles</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("agent_edit_form"):
        role = st.text_input("Active Title Role Descriptor", value=selected_agent.get("role", ""))
        goal = st.text_area("Agent Core Objective Goal", value=selected_agent.get("goal", ""), height=100)
        backstory = st.text_area("Historical Context Backstory", value=selected_agent.get("backstory", ""), height=120)
        
        # Switched Model Provider Selection — open-source first
        llm_options = ["ollama", "groq", "claude", "gpt4", "gemini"]
        current_llm = selected_agent.get("llm_provider", "ollama")
        if current_llm not in llm_options:
            current_llm = "ollama"
        llm = st.selectbox(
            "Assigned LLM Route",
            llm_options,
            index=llm_options.index(current_llm),
            help="ollama=local free | groq=cloud free | claude/gpt4/gemini=commercial"
        )
        
        is_active = st.checkbox("Agent Active Status", value=selected_agent.get("is_active", True))
        
        submit = st.form_submit_button("Update Agent Configuration")
        if submit:
            payload = {
                "name": selected_agent_name,
                "role": role,
                "goal": goal,
                "backstory": backstory,
                "llm_provider": llm,
                "is_active": is_active
            }
            client.update_agent_config(selected_agent["id"], payload)
            st.success(f"Agent '{selected_agent_name}' updated successfully!")
            st.rerun()

with col2:
    st.markdown("""
    <div class="section-header">
        <div class="icon" style="background:rgba(6,182,212,0.1); border:1px solid rgba(6,182,212,0.2);">👥</div>
        <div>
            <div style="font-family:'Outfit'; font-weight:600; color:#f1f5f9; font-size:1.05rem;">Active Roster</div>
            <div style="color:#475569; font-size:0.72rem;">Current agent registry status</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    for a in agents:
        status_label = "Active 🟢" if a.get("is_active", True) else "Inactive 🔴"
        st.markdown(f"""
        <div class="glass-card" style="padding:16px; margin-bottom:10px;">
            <p style="margin:0; font-family:'Outfit'; font-weight:600; color:#f1f5f9;">{a['name']}</p>
            <p style="margin:4px 0 0 0; font-size:0.75rem; color:#64748b;">Route: <strong style="color:#818cf8;">{a.get('llm_provider', 'ollama').upper()}</strong> • {status_label}</p>
        </div>
        """, unsafe_allow_html=True)
