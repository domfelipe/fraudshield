from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Literal
from uuid import UUID
from datetime import datetime


class TriggeredRule(BaseModel):
    rule_id: str
    rule_name: str
    score: int
    explanation: str


class AlertSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    score: int
    status: str
    amount: float
    merchant_name: str
    top_rule: str
    created_at: datetime


class AlertDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    transaction_id: UUID
    score: int
    triggered_rules: List[TriggeredRule]
    explanation: str
    status: str
    assigned_to: Optional[str] = None
    decision: Optional[str] = None
    decided_by: Optional[str] = None
    decided_at: Optional[datetime] = None
    justification: Optional[str] = None
    created_at: datetime
    amount: float = 0
    merchant_name: str = ""
    merchant_category: str = ""
    channel: str = ""


class AlertDecisionRequest(BaseModel):
    decision: Literal["confirmed", "false_positive", "escalated"]
    justification: Optional[str] = None
    notes: Optional[str] = None


class AlertListResponse(BaseModel):
    items: List[AlertSummary]
    total: int
    limit: int
    offset: int
