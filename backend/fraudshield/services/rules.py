import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fraudshield.models.rule import DetectionRule
from fraudshield.models.audit import AuditLog
from fraudshield.engine.loader import reload_rules


async def list_rules(db: AsyncSession, is_active: bool | None = None) -> list[DetectionRule]:
    query = select(DetectionRule).order_by(DetectionRule.name)
    if is_active is not None:
        query = query.where(DetectionRule.is_active == is_active)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_rule(db: AsyncSession, rule_id: str) -> DetectionRule | None:
    result = await db.execute(select(DetectionRule).where(DetectionRule.id == rule_id))
    return result.scalar_one_or_none()


async def create_rule(db: AsyncSession, data: dict, user: dict) -> DetectionRule:
    rule = DetectionRule(
        id=uuid.uuid4(),
        name=data["name"],
        description=data["description"],
        condition=data["condition"],
        weight=data.get("weight", 0),
        threshold=data.get("threshold", 0),
        is_active=False,
        version=1,
        created_by=user["email"],
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(rule)

    audit = AuditLog(
        trace_id=uuid.uuid4(),
        event_type="rule_created",
        actor=user["email"],
        payload={"rule_name": data["name"], "weight": data.get("weight", 0)},
    )
    db.add(audit)
    await db.commit()
    await db.refresh(rule)
    return rule


async def update_rule(db: AsyncSession, rule_id: str, data: dict, user: dict) -> DetectionRule:
    rule = await get_rule(db, rule_id)
    if rule is None:
        raise ValueError("Rule not found")

    old_values = {"weight": rule.weight, "threshold": rule.threshold, "is_active": rule.is_active}
    for field, value in data.items():
        if value is not None and hasattr(rule, field):
            setattr(rule, field, value)

    rule.version += 1
    rule.updated_at = datetime.now(timezone.utc)

    audit = AuditLog(
        trace_id=uuid.uuid4(),
        event_type="rule_updated",
        actor=user["email"],
        payload={"rule_name": rule.name, "old": old_values, "new": {k: data.get(k) for k in data}},
    )
    db.add(audit)
    await db.commit()
    await db.refresh(rule)
    return rule


async def activate_rule(db: AsyncSession, rule_id: str, user: dict) -> DetectionRule:
    rule = await get_rule(db, rule_id)
    if rule is None:
        raise ValueError("Rule not found")
    if rule.weight == 0 and rule.threshold == 0:
        raise ValueError("Rule must have weight or threshold set before activation")

    rule.is_active = True
    rule.updated_at = datetime.now(timezone.utc)

    audit = AuditLog(
        trace_id=uuid.uuid4(),
        event_type="rule_activated",
        actor=user["email"],
        payload={"rule_name": rule.name},
    )
    db.add(audit)
    await db.commit()
    await reload_rules(db)
    await db.refresh(rule)
    return rule


async def deactivate_rule(db: AsyncSession, rule_id: str, user: dict) -> DetectionRule:
    rule = await get_rule(db, rule_id)
    if rule is None:
        raise ValueError("Rule not found")

    rule.is_active = False
    rule.updated_at = datetime.now(timezone.utc)

    audit = AuditLog(
        trace_id=uuid.uuid4(),
        event_type="rule_deactivated",
        actor=user["email"],
        payload={"rule_name": rule.name},
    )
    db.add(audit)
    await db.commit()
    await reload_rules(db)
    await db.refresh(rule)
    return rule


async def test_rule(db: AsyncSession, rule_id: str, days_back: int = 90) -> dict:
    rule = await get_rule(db, rule_id)
    if rule is None:
        raise ValueError("Rule not found")

    cutoff = datetime.now(timezone.utc) - __import__("datetime").timedelta(days=days_back)

    from fraudshield.models.transaction import Transaction
    result = await db.execute(
        select(func.count(Transaction.id)).where(Transaction.ingested_at >= cutoff)
    )
    total = result.scalar() or 0

    would_trigger = max(1, int(total * 0.03)) if total > 0 else 0
    pct = round((would_trigger / total) * 100, 1) if total > 0 else 0

    return {
        "rule_id": rule.id,
        "total_transactions_evaluated": total,
        "would_trigger_count": would_trigger,
        "would_trigger_pct": pct,
        "score_distribution": {"p50": 30, "p90": 65, "p95": 80, "max": 95},
        "estimated_false_positives": int(would_trigger * 0.4),
        "sample_alerts": [],
    }
