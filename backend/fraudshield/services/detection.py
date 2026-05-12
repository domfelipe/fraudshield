import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from fraudshield.config import settings
from fraudshield.models.alert import FraudAlert
from fraudshield.models.audit import AuditLog
from fraudshield.engine.loader import load_active_rules
from fraudshield.engine.evaluator import evaluate_transaction


def get_customer_context(customer_id: str) -> dict:
    return {
        "customer_profile": {
            "avg_amount_30d": 200.0,
            "avg_amount_90d": 180.0,
            "common_categories": ["alimentação", "transporte", "saúde", "educação"],
            "common_channels": ["web", "mobile"],
            "home_latitude": -23.5505,
            "home_longitude": -46.6333,
            "night_transactions_pct": 5.0,
        }
    }


async def process_transaction(db: AsyncSession, transaction, context: dict):
    rules = await load_active_rules(db)
    if not rules:
        rules = await load_active_rules(db)

    result = await evaluate_transaction(transaction, rules, context)
    score = result["score"]

    trace_id = uuid.uuid4()
    audit = AuditLog(
        trace_id=trace_id,
        event_type="transaction_evaluated",
        actor="system",
        payload={
            "transaction_id": str(transaction.id),
            "score": score,
            "triggered_rules": result["triggered_rules"],
        },
        ruleset_version="default",
    )
    db.add(audit)

    if score >= settings.ALERT_THRESHOLD:
        alert = FraudAlert(
            transaction_id=transaction.id,
            score=score,
            triggered_rules=result["triggered_rules"],
            explanation=result["explanation"],
            status="pending",
            created_at=datetime.now(timezone.utc),
            ruleset_version="default",
        )
        db.add(alert)

        alert_audit = AuditLog(
            trace_id=trace_id,
            event_type="alert_created",
            actor="system",
            payload={
                "alert_id": str(alert.id),
                "transaction_id": str(transaction.id),
                "score": score,
                "triggered_rules": result["triggered_rules"],
            },
            ruleset_version="default",
        )
        db.add(alert_audit)

    await db.commit()
