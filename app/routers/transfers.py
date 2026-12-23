from fastapi import Query, Path, APIRouter, Depends, HTTPException, status, Header
from sqlalchemy import select
from typing import Annotated, List
from ..database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..schemas import TransferBase, TransferRead
from ..models import Account, Transfer, LedgerEntry, OutboxEvent
from app.shared import get_account_balance
import uuid

transfer_router = APIRouter(
    prefix="/transfers",
    tags=["transfers"]
)

@transfer_router.get("", status_code=status.HTTP_200_OK, response_model=List[TransferBase], name="transfers:get-all-transfers")
def get_all_transfers(
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
    offset: Annotated[int, Query(le=5)] = 0,
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Transfer)
        .order_by(Transfer.id)
        .offset(offset)
        .limit(limit)
    )

@transfer_router.get("/{transfer_id}", status_code=status.HTTP_200_OK, response_model=TransferBase, name="transfer:get-transfer")
def get_transfer(transfer_id: Annotated[int, Path()], db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if not transfer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Transfer {transfer_id} not found")
    return transfer

@transfer_router.post("", status_code=status.HTTP_201_CREATED, response_model=TransferRead, name="transfers:create-transfer")
def create_transfer(transfer: TransferBase, idempotency_key: uuid.UUID = Header(alias="Idempotency-Key"), db: Session = Depends(get_db)):
    existing = db.scalar(select(Transfer).where(Transfer.idempotency_key==idempotency_key))
    if existing:
        if (existing.transfer_from, existing.transfer_to, existing.amount) != (transfer.transfer_from, transfer.transfer_to, transfer.amount):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Idempotency key reused with a different request")
        return existing
    
    accounts = db.scalars(
        select(Account)
        .where(Account.id.in_([transfer.transfer_from, transfer.transfer_to]))
        .order_by(Account.id)
        .with_for_update()
    ).all()
    if len(accounts) != 2:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account(s) not found")
    balance = get_account_balance(transfer.transfer_from)
    if balance < transfer.amount:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not enough funds")
    new_transfer = Transfer(**transfer.model_dump())
    new_transfer.entries.append(LedgerEntry(account_id=transfer.transfer_from, amount=-transfer.amount))
    new_transfer.entries.append(LedgerEntry(account_id=transfer.transfer_to, amount=transfer.amount))
    db.add(new_transfer)
    try:
        db.flush()
        db.add(OutboxEvent(
            event_type="transfer.completed",
            payload={
                "transfer_id": str(new_transfer.id),
                "from": str(new_transfer.transfer_from),
                "to": str(new_transfer.transfer_to),
                "amount": str(new_transfer.amount),
            },
        ))
        db.commit()
    except IntegrityError:
        db.rollback()
        return db.scalar(select(Transfer).where(Transfer.idempotency_key==idempotency_key))
    db.refresh(new_transfer)
    return new_transfer