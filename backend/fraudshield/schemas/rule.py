from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class DetectionRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str
    condition: str
    weight: int
    threshold: int
    is_active: bool
    version: int
    created_by: str
    created_at: datetime
    updated_at: datetime


class CreateRuleRequest(BaseModel):
    name: str
    description: str
    condition: str
    weight: int = Field(default=0, ge=0, le=100)
    threshold: int = Field(default=0, ge=0, le=100)


class UpdateRuleRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    condition: Optional[str] = None
    weight: Optional[int] = Field(default=None, ge=0, le=100)
    threshold: Optional[int] = Field(default=None, ge=0, le=100)


class TestRuleRequest(BaseModel):
    days_back: int = Field(default=90, le=90)


class TestRuleResponse(BaseModel):
    rule_id: UUID
    total_transactions_evaluated: int
    would_trigger_count: int
    would_trigger_pct: float
    score_distribution: dict
    estimated_false_positives: int
    sample_alerts: List[dict]
