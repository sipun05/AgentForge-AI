import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from frontend.utils.session import init_session, load_theme_css

st.set_page_config(
    page_title="AgentAI Forge | Agentic Intelligence Engine",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_session()
# load_theme_css()
# st.title("Streamlit is working")
# st.write("Hello")
# ═══════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════
st.sidebar.markdown("""
<div style="padding:12px 0 4px 0;">
    <div style="display:flex; align-items:center; gap:10px;">
        <div style="width:36px; height:36px; border-radius:10px; background:linear-gradient(135deg,#6366f1,#06b6d4);
                    display:flex; align-items:center; justify-content:center; font-size:1.2rem; animation: float 3s ease-in-out infinite;">
            🔥
        </div>
        <div>
            <h1 class="gradient-heading" style="font-size:1.5rem; margin:0; line-height:1.2;">AgentAI Forge</h1>
            <p style="font-size:0.6rem; color:#475569; margin:0; letter-spacing:0.2em; text-transform:uppercase;">Intelligence Engine</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

# LLM status chip
llm_mode = os.getenv("DEFAULT_LLM", "ollama").upper()
llm_map = {"OLLAMA": ("Ollama Local", "#34d399"), "GROQ": ("Groq Cloud", "#06b6d4"), "CLAUDE": ("Claude Sonnet", "#818cf8"), "GPT4": ("GPT-4o", "#a78bfa"), "GEMINI": ("Gemini Pro", "#fbbf24")}
llm_name, llm_color = llm_map.get(llm_mode, ("Unknown", "#94a3b8"))
st.sidebar.markdown(f"""
<div style="background:rgba(15,15,30,0.6); backdrop-filter:blur(12px); border:1px solid rgba(99,102,241,0.15);
            border-radius:12px; padding:14px 16px; margin-bottom:16px;">
    <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.2em; color:#475569; margin-bottom:6px;">Active LLM</div>
    <div style="display:flex; align-items:center; gap:8px;">
        <div style="width:8px; height:8px; border-radius:50%; background:{llm_color}; box-shadow:0 0 8px {llm_color}; animation: pulse-green 2s infinite;"></div>
        <span style="font-family:'JetBrains Mono'; font-size:0.82rem; color:{llm_color}; font-weight:500;">{llm_name}</span>
    </div>
    <div style="font-size:0.65rem; color:#475569; margin-top:6px;">Free &bull; No API key required</div>
</div>
""", unsafe_allow_html=True)

# System status
st.sidebar.markdown("""
<div style="background:rgba(15,15,30,0.4); border:1px solid rgba(30,41,59,0.3); border-radius:10px; padding:12px 14px; margin-bottom:12px;">
    <div style="font-size:0.6rem; text-transform:uppercase; letter-spacing:0.2em; color:#475569; margin-bottom:8px;">System Status</div>
    <div style="display:flex; flex-direction:column; gap:6px;">
        <div style="display:flex; align-items:center; gap:6px; font-size:0.75rem;">
            <div class="status-dot online"></div><span style="color:#94a3b8;">API Gateway</span>
        </div>
        <div style="display:flex; align-items:center; gap:6px; font-size:0.75rem;">
            <div class="status-dot online"></div><span style="color:#94a3b8;">SQLite Database</span>
        </div>
        <div style="display:flex; align-items:center; gap:6px; font-size:0.75rem;">
            <div class="status-dot pending"></div><span style="color:#94a3b8;">Redis Queue</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# MAIN CONTENT
# ═══════════════════════════════════════════════════════════
if not st.session_state.authenticated:
    # ─── HERO SECTION ────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding:50px 0 20px 0; animation:slideInUp 0.8s cubic-bezier(0.4,0,0.2,1) both;">
        <div style="font-size:3rem; margin-bottom:12px; animation:float 4s ease-in-out infinite;">🔥</div>
        <h1 class="gradient-heading" style="font-size:3.8rem; margin:0; line-height:1.05; letter-spacing:-0.03em;">
            AgentAI Forge
        </h1>
        <p style="color:#64748b; font-size:1.05rem; margin:16px auto 0; max-width:500px; line-height:1.6;">
            Autonomous B2B prospect discovery powered by<br/>
            multi-agent orchestration & open-source LLMs
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Tech stack badges
    st.markdown("""
    <div style="display:flex; justify-content:center; gap:12px; margin:24px 0 36px 0; flex-wrap:wrap; animation:fadeIn 1.2s ease both;">
        <span style="font-size:0.7rem; color:#818cf8; background:rgba(99,102,241,0.08); padding:6px 16px;
                     border-radius:24px; border:1px solid rgba(99,102,241,0.15); backdrop-filter:blur(8px);
                     transition:all 0.3s ease;">
            🤖 CrewAI Agents
        </span>
        <span style="font-size:0.7rem; color:#06b6d4; background:rgba(6,182,212,0.08); padding:6px 16px;
                     border-radius:24px; border:1px solid rgba(6,182,212,0.15); backdrop-filter:blur(8px);">
            🔌 MCP Protocol
        </span>
        <span style="font-size:0.7rem; color:#34d399; background:rgba(52,211,153,0.08); padding:6px 16px;
                     border-radius:24px; border:1px solid rgba(52,211,153,0.15); backdrop-filter:blur(8px);">
            🧠 Ollama + Groq
        </span>
        <span style="font-size:0.7rem; color:#a78bfa; background:rgba(167,139,250,0.08); padding:6px 16px;
                     border-radius:24px; border:1px solid rgba(167,139,250,0.15); backdrop-filter:blur(8px);">
            📊 DeepEval QA
        </span>
    </div>
    """, unsafe_allow_html=True)

    # ─── LOGIN FORM ──────────────────────────────────────
    col1, col2, col3 = st.columns([1.3, 1.4, 1.3])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)

        st.markdown("""
        <div style="text-align:center; margin-bottom:24px;">
            <h2 style="color:#f1f5f9; font-family:'Space Grotesk'; margin:0; font-size:1.4rem;">Welcome Back</h2>
            <p style="color:#475569; font-size:0.8rem; margin:6px 0 0 0;">Sign in to your intelligence workspace</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            email = st.text_input("Email", placeholder="sdr@company.com", label_visibility="collapsed")
            password = st.text_input("Password", type="password", placeholder="Enter passcode", label_visibility="collapsed")
            submitted = st.form_submit_button("Launch Workspace")

            if submitted:
                success = st.session_state.api_client.login(email, password)
                if success:
                    st.session_state.authenticated = True
                    st.session_state.user_email = email
                    st.rerun()
                else:
                    st.error("Invalid credentials. Use test@test.com / password123")

        st.markdown("""
        <p style="text-align:center; color:#334155; font-size:0.7rem; margin-top:12px;">
            Demo: test@test.com / password123
        </p>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ─── FEATURE CARDS ───────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)
    features = [
        ("f1", f1, "🤖", "9 AI Agents", "Hierarchical CrewAI pipeline with manager delegation", "#6366f1"),
        ("f2", f2, "🔍", "Smart Discovery", "Auto-detect funding, hiring signals & ICP matches", "#06b6d4"),
        ("f3", f3, "📊", "Quality Assurance", "DeepEval faithfulness, relevancy & hallucination checks", "#a78bfa"),
        ("f4", f4, "⚡", "Zero Cost LLMs", "Ollama local + Groq cloud inference, no API bills", "#34d399"),
    ]
    for fid, col, icon, title, desc, color in features:
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="text-align:center; cursor:pointer;">
                <div style="font-size:2.2rem; margin-bottom:10px; filter:drop-shadow(0 0 8px {color}40);">{icon}</div>
                <div style="font-family:'Space Grotesk'; font-weight:600; color:#f1f5f9; font-size:0.95rem;">{title}</div>
                <div style="color:#475569; font-size:0.72rem; margin-top:6px; line-height:1.4;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <p style="text-align:center; font-size:0.65rem; color:#334155; margin-top:40px; letter-spacing:0.08em;">
        Built with CrewAI &bull; MCP Protocol &bull; Ollama &bull; Groq &bull; DeepEval &bull; FastAPI &bull; Streamlit
    </p>
    """, unsafe_allow_html=True)

else:
    # ═══════════════════════════════════════════════════════
    # AUTHENTICATED DASHBOARD
    # ═══════════════════════════════════════════════════════
    st.markdown("""
    <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px;">
        <div>
            <h1 class="gradient-heading" style="font-size:2.2rem; margin:0;">Command Center</h1>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <p style="color:#64748b; margin:-8px 0 24px 0; font-size:0.88rem;">
        Welcome back, <span style="color:#818cf8; font-weight:600;">{st.session_state.user_email}</span>
        &nbsp;&mdash;&nbsp; Navigate the sidebar to manage ICPs, trigger agent runs, or review leads.
    </p>
    """, unsafe_allow_html=True)

    analytics = st.session_state.api_client.get_dashboard_analytics()

    # KPI grid
    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        (c1, analytics["total_runs"], "Completed Runs", "🚀", "#6366f1"),
        (c2, analytics["companies_sourced"], "Companies Sourced", "🏢", "#06b6d4"),
        (c3, analytics["contacts_enriched"], "Enriched Contacts", "👤", "#a78bfa"),
        (c4, f'{analytics["approval_rate"]}%', "Approval Rate", "📈", "#34d399"),
    ]
    for col, val, label, icon, accent in kpis:
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                    <div>
                        <div class="kpi-value" style="background:linear-gradient(135deg,{accent},#f1f5f9);
                                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;">{val}</div>
                        <div class="kpi-label">{label}</div>
                    </div>
                    <div style="font-size:1.8rem; opacity:0.15; filter:drop-shadow(0 0 6px {accent});">{icon}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Recommendation + Quick actions
    r_col, a_col = st.columns([2, 1])
    with r_col:
        st.markdown(f"""
        <div style="background:rgba(99,102,241,0.05); backdrop-filter:blur(12px);
                    border:1px solid rgba(99,102,241,0.15); border-radius:14px; padding:20px 24px;
                    animation:slideInUp 0.9s ease-out both;">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                <span style="font-size:0.95rem;">💡</span>
                <span style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#818cf8; font-weight:600;">AI Recommendation</span>
            </div>
            <p style="color:#94a3b8; font-size:0.85rem; margin:0; line-height:1.5;">{analytics["recommendation"]}</p>
        </div>
        """, unsafe_allow_html=True)
    with a_col:
        st.markdown("""
        <div style="background:rgba(15,15,30,0.5); backdrop-filter:blur(12px);
                    border:1px solid rgba(30,41,59,0.3); border-radius:14px; padding:20px 24px;
                    animation:slideInUp 1.0s ease-out both;">
            <div style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#475569; font-weight:600; margin-bottom:12px;">Quick Actions</div>
            <div style="display:flex; flex-direction:column; gap:8px;">
                <div style="display:flex; align-items:center; gap:8px; color:#94a3b8; font-size:0.8rem;">
                    <span>🎯</span> Configure ICP Targets
                </div>
                <div style="display:flex; align-items:center; gap:8px; color:#94a3b8; font-size:0.8rem;">
                    <span>🚀</span> Launch Discovery Run
                </div>
                <div style="display:flex; align-items:center; gap:8px; color:#94a3b8; font-size:0.8rem;">
                    <span>📋</span> Review Pending Leads
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
