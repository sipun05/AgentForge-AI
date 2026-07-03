from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, BigInteger, Numeric, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class Company(Base):
    __tablename__ = "companies"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = Column(String(36), ForeignKey("runs.id"), nullable=False)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), nullable=True)
    industry = Column(String(100), nullable=True)
    employee_count = Column(Integer, nullable=True)
    hq_location = Column(String(255), nullable=True)
    funding_stage = Column(String(50), nullable=True)
    funding_amount = Column(BigInteger, nullable=True)
    
    # Text-array resolved as comma-separated or JSON list
    tech_stack = Column(Text, nullable=True)
    
    linkedin_url = Column(String(500), nullable=True)
    website = Column(String(500), nullable=True)
    trigger_type = Column(String(100), nullable=True)
    trigger_description = Column(Text, nullable=True)
    
    icp_score = Column(Integer, default=0)
    icp_score_breakdown = Column(JSON, nullable=True)  # Store JSON dictionary of scoring rules
    confidence_score = Column(Numeric(3, 2), default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("Run", back_populates="companies")
    contacts = relationship("Contact", back_populates="company", cascade="all, delete-orphan")
    prospects = relationship("Prospect", back_populates="company", cascade="all, delete-orphan")
