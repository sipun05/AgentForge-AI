from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = Column(String(36), ForeignKey("companies.id"), nullable=False)
    run_id = Column(String(36), ForeignKey("runs.id"), nullable=False)
    
    full_name = Column(String(255), nullable=True)
    job_title = Column(String(255), nullable=True)
    seniority = Column(String(50), nullable=True)  # C-Suite | VP | Director | Manager
    
    email = Column(String(255), nullable=True)
    email_verified = Column(Boolean, default=False)
    phone = Column(String(50), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    
    # Text-array resolved as comma-separated or json string
    recent_activity = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    company = relationship("Company", back_populates="contacts")
    run = relationship("Run", back_populates="contacts")
    prospects = relationship("Prospect", back_populates="contact", cascade="all, delete-orphan")
