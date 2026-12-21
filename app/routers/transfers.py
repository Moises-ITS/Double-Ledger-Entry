from fastapi import FastAPI, Query, Path, APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from typing import Annotated, List
from ..database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..schemas import AccountBase, LedgerEntryBase, TransferBase, TransferRead
from ..models import Account, Transfer, LedgerEntry
from shared import get_account_balance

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
def create_transfer(transfer: TransferBase, db: Session = Depends(get_db)):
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
    try:
        db.add(new_transfer)
        db.commit()
        db.refresh(new_transfer)
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="User data conflicts with database constraints")
    return new_transfer