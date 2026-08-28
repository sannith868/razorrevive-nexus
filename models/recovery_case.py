from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, String, Text
from models.database import Base

class RecoveryCase(Base):
    __tablename__ = "recovery_cases"
    case_id = Column(String, primary_key=True)
    transaction_id = Column(String, unique=True, nullable=False)
    customer_id = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    event_type = Column(String, nullable=False)
    failure_reason = Column(String, nullable=False)
    recommended_strategy = Column(String, nullable=False)
    decision_confidence = Column(Float, default=0)
    safety_status = Column(String, nullable=False)
    payment_link_id = Column(String)
    payment_link_url = Column(String)
    status = Column(String, default="DETECTED")
    recovered = Column(Boolean, default=False)
    recovered_amount = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditEvent(Base):
    __tablename__ = "audit_events"
    event_id = Column(String, primary_key=True)
    case_id = Column(String, nullable=False, index=True)
    agent_name = Column(String, nullable=False)
    action = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    explanation = Column(Text)
    event_metadata = Column(Text)
    policy_version = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

