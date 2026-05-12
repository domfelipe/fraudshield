from pydantic import BaseModel
from typing import Optional


class DashboardMetrics(BaseModel):
    period: str
    total_transactions: int
    total_alerts: int
    fraud_rate_pct: float
    false_positive_rate_pct: float
    avg_decision_time_seconds: Optional[float] = None
    alerts_by_status: dict
    alerts_by_hour: list[dict]
    top_triggering_rules: list[dict]
    score_distribution: dict
