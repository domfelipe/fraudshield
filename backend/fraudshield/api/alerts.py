from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from fraudshield.db import get_db
from fraudshield.auth import get_current_user
from fraudshield.schemas.alert import AlertDetail, AlertDecisionRequest, AlertListResponse
from fraudshield.services.alerts import list_alerts, get_alert, decide_alert


def _enrich_alert(alert):
    tx = alert.transaction
    return AlertDetail(
        id=alert.id,
        transaction_id=alert.transaction_id,
        score=alert.score,
        triggered_rules=alert.triggered_rules or [],
        explanation=alert.explanation or "",
        status=alert.status,
        assigned_to=alert.assigned_to,
        decision=alert.decision,
        decided_by=alert.decided_by,
        decided_at=alert.decided_at,
        justification=alert.justification,
        created_at=alert.created_at,
        amount=float(tx.amount) if tx else 0,
        merchant_name=tx.merchant_name if tx else "",
        merchant_category=tx.merchant_category if tx else "",
        channel=tx.channel if tx else "",
    )

router = APIRouter(prefix="/api/v1/alerts", tags=["Alerts"])


@router.get("/", response_model=AlertListResponse)
async def list_alerts_endpoint(
    status: str | None = Query(None),
    min_score: int | None = Query(None, ge=0, le=100),
    from_date: datetime | None = Query(None),
    to_date: datetime | None = Query(None),
    triggered_rule: str | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await list_alerts(db, status=status, min_score=min_score, from_date=from_date, to_date=to_date, limit=limit, offset=offset)


@router.get("/{alert_id}", response_model=AlertDetail)
async def get_alert_endpoint(
    alert_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    alert = await get_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return _enrich_alert(alert)


@router.post("/{alert_id}/decide", response_model=AlertDetail)
async def decide_alert_endpoint(
    alert_id: str,
    body: AlertDecisionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        alert = await decide_alert(db, alert_id, body.decision, current_user, body.justification)
        await db.refresh(alert, ["transaction"])
        return _enrich_alert(alert)
    except ValueError as e:
        raise HTTPException(status_code=409 if "already decided" in str(e) else 404, detail=str(e))
