from sqlalchemy import Column, String, Numeric, DateTime, Float, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from fraudshield.models.base import Base, UUIDPrimaryKeyMixin


class Transaction(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "transactions"

    external_id = Column(String(255), unique=True, nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    merchant_name = Column(String(255), nullable=False)
    merchant_category = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    customer_id = Column(String(128), nullable=False, index=True)
    channel = Column(String(20), nullable=False)
    transaction_at = Column(DateTime(timezone=True), nullable=False, index=True)
    ingested_at = Column(DateTime(timezone=True), server_default="now()", nullable=False)
    ruleset_version = Column(String(20), nullable=True)
    raw_payload = Column(JSONB, nullable=False)

    alert = relationship("FraudAlert", back_populates="transaction", uselist=False)

    __table_args__ = (
        Index("idx_transactions_customer_id", "customer_id"),
        Index("idx_transactions_transaction_at", "transaction_at"),
    )
