import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fraudshield.db import get_db
from fraudshield.auth import get_current_user
from fraudshield.api.deps import get_api_key
from fraudshield.models.transaction import Transaction
from fraudshield.schemas.transaction import TransactionIngestRequest, TransactionAccepted, TransactionDetail
from fraudshield.services.ingestion import ingest_transaction

router = APIRouter(prefix="/api/v1/transactions", tags=["Transactions"])


@router.post("/ingest", response_model=TransactionAccepted, status_code=202)
async def ingest_transaction_endpoint(
    body: TransactionIngestRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    result = await ingest_transaction(db, body)
    return TransactionAccepted(
        transaction_id=uuid.UUID(result["transaction_id"]),
        status=result["status"],
        trace_id=result["trace_id"],
    )


@router.get("/{transaction_id}", response_model=TransactionDetail)
async def get_transaction_endpoint(
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    query = select(Transaction).options(selectinload(Transaction.alert)).where(Transaction.id == transaction_id)
    result = await db.execute(query)
    tx = result.scalar_one_or_none()
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx
