from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(String(50), default="user")  # user | admin
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    icp_configs = relationship("ICPConfig", back_populates="user", cascade="all, delete-orphan")
    agent_configs = relationship("AgentConfig", back_populates="user", cascade="all, delete-orphan")
    runs = relationship("Run", back_populates="user", cascade="all, delete-orphan")


class ICPConfig(Base):
    __tablename__ = "icp_configs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    
    industries = Column(Text, nullable=True)     # comma-separated e.g. "SaaS, Fintech"
    company_size_min = Column(Integer, default=50)
    company_size_max = Column(Integer, default=500)
    funding_stages = Column(Text, nullable=True)  # comma-separated e.g. "Series A, Series B"
    geographies = Column(Text, nullable=True)     # comma-separated e.g. "US, UK"
    trigger_types = Column(Text, nullable=True)   # comma-separated e.g. "funding, hiring"
    target_personas = Column(Text, nullable=True) # comma-separated e.g. "VP Sales, Head HR"
    tech_stack = Column(Text, nullable=True)      # comma-separated e.g. "React, AWS"
    icp_score_threshold = Column(Integer, default=60)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="icp_configs")
    runs = relationship("Run", back_populates="icp_config", cascade="all, delete-orphan")
