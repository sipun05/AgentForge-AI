from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    # Relationships
    icp_configs = relationship("ICPConfig", back_populates="user")
    runs = relationship("DiscoveryRun", back_populates="user")
    agent_configs = relationship("AgentConfig", back_populates="user")


class ICPConfig(Base):
    __tablename__ = "icp_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    min_size = Column(Integer, default=50)
    max_size = Column(Integer, default=500)
    industries = Column(String, nullable=False)  # Comma-separated or JSON string
    triggers = Column(String, nullable=False)    # Comma-separated or JSON string
    personas = Column(String, nullable=False)    # Comma-separated or JSON string
    geography = Column(String, default="United States")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="icp_configs")
    runs = relationship("DiscoveryRun", back_populates="icp_config")


class DiscoveryRun(Base):
    __tablename__ = "discovery_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    icp_config_id = Column(Integer, ForeignKey("icp_configs.id"), nullable=False)
    status = Column(String, default="RUNNING")  # RUNNING, AWAITING_REVIEW, COMPLETED, FAILED
    progress = Column(Integer, default=0)       # 0 to 100
    companies_found = Column(Integer, default=0)
    contacts_enriched = Column(Integer, default=0)
    
    # DeepEval Metrics (Aggregated)
    faithfulness_score = Column(Float, default=0.0)
    relevancy_score = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="runs")
    icp_config = relationship("ICPConfig", back_populates="runs")
    prospects = relationship("Prospect", back_populates="run", cascade="all, delete-orphan")
    logs = relationship("AgentLog", back_populates="run", cascade="all, delete-orphan")


class Prospect(Base):
    __tablename__ = "prospects"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("discovery_runs.id"), nullable=False)
    status = Column(String, default="PENDING")  # PENDING, APPROVED, REJECTED
    
    # Company details
    company_name = Column(String, nullable=False)
    company_website = Column(String, nullable=True)
    company_size = Column(Integer, nullable=True)
    company_industry = Column(String, nullable=True)
    company_funding = Column(String, nullable=True)
    company_trigger_event = Column(Text, nullable=True)
    
    # Contact details
    contact_name = Column(String, nullable=True)
    contact_title = Column(String, nullable=True)
    contact_email = Column(String, nullable=True)
    contact_phone = Column(String, nullable=True)
    contact_linkedin = Column(String, nullable=True)
    
    # Scoring & Action
    icp_match_score = Column(Integer, default=0)
    notes = Column(Text, nullable=True)
    recommended_next_action = Column(Text, nullable=True)
    
    # DeepEval verification metrics per prospect
    faithfulness_score = Column(Float, default=0.0)
    relevancy_score = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("DiscoveryRun", back_populates="prospects")


class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("discovery_runs.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    log_message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("DiscoveryRun", back_populates="logs")


# --- v2.0 Platform Service Models ---

class Tool(Base):
    __tablename__ = "tools"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, default="Search")  # Search, Scraping, Contacts, Notification, Custom
    is_enabled = Column(Boolean, default=True)
    health_status = Column(String, default="HEALTHY")  # HEALTHY, DEGRADED, UNREACHABLE
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AgentConfig(Base):
    __tablename__ = "agent_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)  # e.g., Web Monitor Agent
    role = Column(String, nullable=False)
    goal = Column(Text, nullable=False)
    backstory = Column(Text, nullable=False)
    llm_model = Column(String, default="Claude 3.5 Sonnet")  # Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro
    tools_list = Column(Text, default="")  # Comma-separated enabled tool names (e.g. Brave Search, Scraper)

    # Relationships
    user = relationship("User", back_populates="agent_configs")


class Plugin(Base):
    __tablename__ = "plugins"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)
    icon = Column(String, default="🔌")
    is_installed = Column(Boolean, default=False)
    author = Column(String, default="Community")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
