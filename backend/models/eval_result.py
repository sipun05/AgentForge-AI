from sqlalchemy import Column, String, DateTime, Numeric, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.core.database import Base

class EvalResult(Base):
    __tablename__ = "eval_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = Column(String(36), ForeignKey("runs.id"), nullable=False)
    agent_name = Column(String(100), nullable=True)
    
    faithfulness_score = Column(Numeric(4, 3), default=1.000)
    relevancy_score = Column(Numeric(4, 3), default=1.000)
    hallucination_score = Column(Numeric(4, 3), default=0.000)
    contextual_precision = Column(Numeric(4, 3), default=1.000)
    overall_score = Column(Numeric(4, 3), default=1.000)
    
    eval_details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("Run", back_populates="eval_results")
