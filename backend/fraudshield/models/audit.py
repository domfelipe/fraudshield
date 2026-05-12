import uuid
from sqlalchemy import Column, String, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from fraudshield.models.base import Base, UUIDPrimaryKeyMixin


class AuditLog(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "audit_logs"

    trace_id = Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    event_type = Column(String(50), nullable=False)
    event_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    actor = Column(String(255), nullable=True)
    payload = Column(JSONB, nullable=False)
    ruleset_version = Column(String(20), nullable=True)

    __table_args__ = (
        Index("idx_audit_trace_id", "trace_id"),
        Index("idx_audit_event_type", "event_type"),
        Index("idx_audit_event_at", "event_at"),
    )
