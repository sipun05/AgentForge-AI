from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class Prospect(Base):
    __tablename__ = "prospects"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = Column(String(36), ForeignKey("runs.id"), nullable=False)
    company_id = Column(String(36), ForeignKey("companies.id"), nullable=False)
    contact_id = Column(String(36), ForeignKey("contacts.id"), nullable=False)
    status = Column(String(50), default="pending")  # pending | approved | rejected | edited
    
    executive_summary = Column(Text, nullable=True)
    outreach_angle = Column(Text, nullable=True)
    next_best_action = Column(String(100), nullable=True)  # call | email | linkedin
    suggested_subject_line = Column(String(500), nullable=True)
    
    # Text-array resolved as comma-separated
    icp_match_reasons = Column(Text, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    
    reviewed_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("Run", back_populates="prospects")
    company = relationship("Company", back_populates="prospects")
    contact = relationship("Contact", back_populates="prospects")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
