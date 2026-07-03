from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class AgentConfig(Base):
    __tablename__ = "agent_configs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=True)
    role = Column(String(255), nullable=True)
    goal = Column(Text, nullable=True)
    backstory = Column(Text, nullable=True)
    llm_provider = Column(String(50), default="claude")  # claude | gpt4 | gemini
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="agent_configs")
    tool_settings = relationship("AgentToolSettings", back_populates="agent_config", cascade="all, delete-orphan")


class AgentToolSettings(Base):
    __tablename__ = "agent_tool_settings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_config_id = Column(String(36), ForeignKey("agent_configs.id"), nullable=False)
    tool_name = Column(String(100), ForeignKey("tool_registry.name"), nullable=False)
    is_enabled = Column(Boolean, default=True)

    __table_args__ = (
        UniqueConstraint('agent_config_id', 'tool_name', name='_agent_tool_uc'),
    )

    # Relationships
    agent_config = relationship("AgentConfig", back_populates="tool_settings")
    tool = relationship("ToolRegistry", foreign_keys=[tool_name])
