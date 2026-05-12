from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from fraudshield.models.base import Base, UUIDPrimaryKeyMixin


class FraudAlert(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "fraud_alerts"

    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=False)
    score = Column(Integer, nullable=False)
    triggered_rules = Column(JSONB, nullable=False)
    explanation = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    assigned_to = Column(String(255), nullable=True)
    decision = Column(String(20), nullable=True)
    decided_by = Column(String(255), nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    justification = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    ruleset_version = Column(String(20), nullable=True)

    transaction = relationship("Transaction", back_populates="alert")

    __table_args__ = (
        Index("idx_alerts_status", "status"),
        Index("idx_alerts_created_at", "created_at"),
        Index("idx_alerts_transaction_id", "transaction_id"),
    )
