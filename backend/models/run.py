from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class Run(Base):
    __tablename__ = "runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    icp_config_id = Column(String(36), ForeignKey("icp_configs.id"), nullable=False)
    status = Column(String(50), default="pending")  # pending, running, awaiting_review, complete, failed
    current_agent = Column(String(100), nullable=True) # for progress tracking
    
    companies_found = Column(Integer, default=0)
    contacts_found = Column(Integer, default=0)
    prospects_approved = Column(Integer, default=0)
    llm_tokens_used = Column(Integer, default=0)
    excel_file_path = Column(String(500), nullable=True)
    
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="runs")
    icp_config = relationship("ICPConfig", back_populates="runs")
    companies = relationship("Company", back_populates="run", cascade="all, delete-orphan")
    prospects = relationship("Prospect", back_populates="run", cascade="all, delete-orphan")
    eval_results = relationship("EvalResult", back_populates="run", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="run", cascade="all, delete-orphan")
    
    # Trace logs monitor (AgentLog)
    logs = relationship("AgentLog", back_populates="run", cascade="all, delete-orphan")


class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(36), ForeignKey("runs.id"), nullable=False)
    agent_name = Column(String(100), nullable=False)
    log_message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    run = relationship("Run", back_populates="logs")
