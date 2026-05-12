from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from uuid import UUID
from datetime import datetime
from fraudshield.schemas.alert import AlertDetail


class TransactionIngestRequest(BaseModel):
    external_id: str
    amount: float = Field(gt=0.01)
    merchant_name: str
    merchant_category: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    customer_id: str
    channel: Literal["web", "mobile", "pos"]
    transaction_at: datetime


class TransactionAccepted(BaseModel):
    transaction_id: UUID
    status: str
    trace_id: UUID


class TransactionDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    external_id: str
    amount: float
    merchant_name: str
    merchant_category: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    customer_id: str
    channel: str
    transaction_at: datetime
    ingested_at: datetime
    alert: Optional[AlertDetail] = None
