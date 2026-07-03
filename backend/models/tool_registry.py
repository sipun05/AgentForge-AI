from sqlalchemy import Column, String, DateTime, Boolean, Text
from datetime import datetime
import uuid
from backend.core.database import Base

class ToolRegistry(Base):
    __tablename__ = "tool_registry"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    mcp_server_url = Column(String(500), nullable=True)
    required_api_key = Column(String(100), nullable=True)
    is_globally_enabled = Column(Boolean, default=True)
    health_status = Column(String(20), default="unknown")  # healthy | degraded | down
    last_health_check = Column(DateTime, nullable=True)
