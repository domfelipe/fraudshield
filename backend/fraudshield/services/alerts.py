import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone
from fraudshield.models.alert import FraudAlert
from fraudshield.models.audit import AuditLog
from fraudshield.schemas.alert import AlertListResponse, AlertSummary


async def list_alerts(
    db: AsyncSession,
    status: str | None = None,
    min_score: int | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
    limit: int = 50,
    offset: int = 0,
) -> AlertListResponse:
    base_query = select(FraudAlert).join(FraudAlert.transaction)

    conditions = []
    if status:
        conditions.append(FraudAlert.status == status)
    if min_score is not None:
        conditions.append(FraudAlert.score >= min_score)
    if from_date:
        conditions.append(FraudAlert.created_at >= from_date)
    if to_date:
        conditions.append(FraudAlert.created_at <= to_date)

    if conditions:
        base_query = base_query.where(and_(*conditions))

    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = base_query.order_by(FraudAlert.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    alerts = result.scalars().all()

    items = []
    for alert in alerts:
        tx = alert.transaction
        top_rule = alert.triggered_rules[0]["rule_name"] if alert.triggered_rules else "unknown"
        items.append(
            AlertSummary(
                id=alert.id,
                score=alert.score,
                status=alert.status,
                amount=float(tx.amount),
                merchant_name=tx.merchant_name,
                top_rule=top_rule,
                created_at=alert.created_at,
            )
        )

    return AlertListResponse(items=items, total=total, limit=limit, offset=offset)


async def get_alert(db: AsyncSession, alert_id: str) -> FraudAlert | None:
    query = select(FraudAlert).options(selectinload(FraudAlert.transaction)).where(FraudAlert.id == alert_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def decide_alert(
    db: AsyncSession,
    alert_id: str,
    decision: str,
    user: dict,
    justification: str | None = None,
) -> FraudAlert:
    alert = await get_alert(db, alert_id)
    if alert is None:
        raise ValueError("Alert not found")
    if alert.status != "pending":
        raise ValueError("Alert already decided")

    alert.status = decision
    alert.decision = decision
    alert.decided_by = user["email"]
    alert.decided_at = datetime.now(timezone.utc)
    alert.justification = justification

    audit = AuditLog(
        trace_id=uuid.uuid4(),
        event_type="decision_made",
        actor=user["email"],
        payload={
            "alert_id": str(alert.id),
            "transaction_id": str(alert.transaction_id),
            "decision": decision,
            "justification": justification,
            "previous_score": alert.score,
        },
        ruleset_version=alert.ruleset_version,
    )
    db.add(audit)
    await db.commit()
    await db.refresh(alert)
    return alert
