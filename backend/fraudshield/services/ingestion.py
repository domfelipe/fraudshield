import uuid
import json
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from fraudshield.models.transaction import Transaction
from fraudshield.schemas.transaction import TransactionIngestRequest
from fraudshield.services.detection import process_transaction, get_customer_context


async def ingest_transaction(db: AsyncSession, data: TransactionIngestRequest) -> dict:
    trace_id = uuid.uuid4()

    transaction = Transaction(
        id=uuid.uuid4(),
        external_id=data.external_id,
        amount=data.amount,
        merchant_name=data.merchant_name,
        merchant_category=data.merchant_category,
        latitude=data.latitude,
        longitude=data.longitude,
        customer_id=data.customer_id,
        channel=data.channel,
        transaction_at=data.transaction_at,
        ingested_at=datetime.now(timezone.utc),
        ruleset_version="default",
        raw_payload=json.loads(data.model_dump_json()),
    )

    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)

    context = get_customer_context(data.customer_id)
    await process_transaction(db, transaction, context)

    return {"transaction_id": str(transaction.id), "status": "accepted", "trace_id": str(trace_id)}
