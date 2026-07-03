import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from frontend.utils.session import init_session, load_theme_css

init_session()
load_theme_css()

if not st.session_state.authenticated:
    st.warning("Please sign in from the main home page before accessing this tab.")
    st.stop()

st.markdown('<h1 class="gradient-heading">Workspace Settings & Credentials</h1>', unsafe_allow_html=True)
st.markdown("""
<p style="color:#64748b; margin-top:-10px;">
    Configure LLM providers, MCP tool keys, and system endpoints. Changes are saved to <code>.env</code> instantly.
</p>
""", unsafe_allow_html=True)

with st.form("settings_form"):
    # ---- Open-Source LLMs ----
    st.markdown("""
    <div style="background:rgba(99,102,241,0.06); border:1px solid rgba(99,102,241,0.15); border-radius:12px; padding:16px 20px; margin-bottom:16px;">
        <span style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#818cf8; font-weight:600;">Open-Source LLMs (FREE)</span>
    </div>
    """, unsafe_allow_html=True)

    current_llm = (os.getenv("DEFAULT_LLM") or "ollama").lower()
    if current_llm not in ["ollama", "groq", "claude", "gpt4", "gemini"]:
        current_llm = "ollama"

    default_llm = st.selectbox(
        "Default LLM Provider",
        ["ollama", "groq", "claude", "gpt4", "gemini"],
        index=["ollama", "groq", "claude", "gpt4", "gemini"].index(current_llm),
        help="Ollama = local free, Groq = cloud free tier, others need API keys"
    )
    ollama_url = st.text_input("Ollama Server URL", value=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    groq = st.text_input("Groq API Key (free at console.groq.com)", type="password", value=os.getenv("GROQ_API_KEY", ""))

    # ---- Commercial LLMs ----
    st.markdown("""
    <div style="background:rgba(245,158,11,0.06); border:1px solid rgba(245,158,11,0.15); border-radius:12px; padding:16px 20px; margin:16px 0;">
        <span style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#fbbf24; font-weight:600;">Commercial LLMs (Optional)</span>
    </div>
    """, unsafe_allow_html=True)

    anthropic = st.text_input("Anthropic Claude API Key", type="password", value=os.getenv("ANTHROPIC_API_KEY", ""))
    openai = st.text_input("OpenAI GPT API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
    gemini = st.text_input("Google Gemini API Key", type="password", value=os.getenv("GOOGLE_API_KEY", ""))

    # ---- MCP Keys ----
    st.markdown("""
    <div style="background:rgba(6,182,212,0.06); border:1px solid rgba(6,182,212,0.15); border-radius:12px; padding:16px 20px; margin:16px 0;">
        <span style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#06b6d4; font-weight:600;">MCP Tool Credentials</span>
    </div>
    """, unsafe_allow_html=True)

    brave = st.text_input("Brave Search API Key", type="password", value=os.getenv("BRAVE_SEARCH_API_KEY", ""))
    firecrawl = st.text_input("Firecrawl Scraper API Key", type="password", value=os.getenv("FIRECRAWL_API_KEY", ""))
    apollo = st.text_input("Apollo Sourcing API Key", type="password", value=os.getenv("APOLLO_API_KEY", ""))

    # ---- System ----
    st.markdown("""
    <div style="background:rgba(16,185,129,0.06); border:1px solid rgba(16,185,129,0.15); border-radius:12px; padding:16px 20px; margin:16px 0;">
        <span style="font-size:0.7rem; text-transform:uppercase; letter-spacing:0.15em; color:#34d399; font-weight:600;">System & Notifications</span>
    </div>
    """, unsafe_allow_html=True)

    slack = st.text_input("Slack Channel Webhook URL", value=os.getenv("SLACK_WEBHOOK_URL", ""))
    db_url = st.text_input("Database URL", value=os.getenv("DATABASE_URL", "sqlite:///./agentai_forge.db"))
    redis_url = st.text_input("Redis Queue URL", value=os.getenv("REDIS_URL", "redis://localhost:6379"))

    submitted = st.form_submit_button("Save Configuration")
    if submitted:
        # Update environment variables
        os.environ["DEFAULT_LLM"] = default_llm
        os.environ["OLLAMA_BASE_URL"] = ollama_url
        os.environ["GROQ_API_KEY"] = groq
        os.environ["ANTHROPIC_API_KEY"] = anthropic
        os.environ["OPENAI_API_KEY"] = openai
        os.environ["GOOGLE_API_KEY"] = gemini
        os.environ["BRAVE_SEARCH_API_KEY"] = brave
        os.environ["FIRECRAWL_API_KEY"] = firecrawl
        os.environ["APOLLO_API_KEY"] = apollo
        os.environ["SLACK_WEBHOOK_URL"] = slack
        os.environ["DATABASE_URL"] = db_url
        os.environ["REDIS_URL"] = redis_url

        # Persist to .env file
        try:
            env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
            with open(env_path, "w", encoding="utf-8") as f:
                f.write("# AgentAI Forge v3.0 Environment Configuration\n\n")
                f.write(f"DEFAULT_LLM={default_llm}\n")
                f.write(f"OLLAMA_BASE_URL={ollama_url}\n")
                f.write(f"GROQ_API_KEY={groq}\n\n")
                f.write(f"ANTHROPIC_API_KEY={anthropic}\n")
                f.write(f"OPENAI_API_KEY={openai}\n")
                f.write(f"GOOGLE_API_KEY={gemini}\n\n")
                f.write(f"BRAVE_SEARCH_API_KEY={brave}\n")
                f.write(f"FIRECRAWL_API_KEY={firecrawl}\n")
                f.write(f"APOLLO_API_KEY={apollo}\n\n")
                f.write(f"DATABASE_URL={db_url}\n")
                f.write(f"REDIS_URL={redis_url}\n\n")
                f.write(f"JWT_SECRET={os.getenv('JWT_SECRET', 'agentaiforgesecretkey123')}\n")
                f.write(f"JWT_EXPIRE_MINUTES={os.getenv('JWT_EXPIRE_MINUTES', '1440')}\n\n")
                f.write(f"SLACK_WEBHOOK_URL={slack}\n")
            st.success("Configuration saved to .env and applied to workspace!")
        except Exception as e:
            st.success("Configuration updated in memory (runtime only).")
