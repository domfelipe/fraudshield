from sqlalchemy import Column, String, Integer, Boolean, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from fraudshield.models.base import Base, UUIDPrimaryKeyMixin


class DetectionRule(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "detection_rules"

    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=False)
    condition = Column(Text, nullable=False)
    weight = Column(Integer, nullable=False, default=0)
    threshold = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=False)
    version = Column(Integer, nullable=False, default=1)
    created_by = Column(String(255), nullable=False, default="system")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class RuleSnapshot(Base):
    __tablename__ = "rule_snapshots"

    version = Column(String(20), primary_key=True, nullable=False)
    rules_json = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_by = Column(String(255), nullable=False, default="system")
