from sqlalchemy import Column, String, DateTime, Boolean, Integer, Numeric, Text, ForeignKey
from datetime import datetime
import uuid
from backend.core.database import Base

class Plugin(Base):
    __tablename__ = "plugins"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    author = Column(String(255), nullable=True)
    version = Column(String(50), nullable=True)
    mcp_server_url = Column(String(500), nullable=True)
    category = Column(String(100), nullable=True)  # search | enrichment | export | notification
    
    downloads = Column(Integer, default=0)
    rating = Column(Numeric(3, 2), default=5.00)
    is_published = Column(Boolean, default=False)
    published_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
