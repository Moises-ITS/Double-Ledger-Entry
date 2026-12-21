from typing import Annotated
from fastapi import Path, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import Account, LedgerEntry
from sqlalchemy import select, func
from decimal import Decimal
from database import get_db
import secrets
import uuid

def get_account_balance(
    account_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Account {account_id} not found")
    stmt = db.scalar(
        select(func.coalesce(func.sum(LedgerEntry.amount), 0))
        .where(LedgerEntry.account_id == account_id)
    )
    return stmt if stmt else Decimal("0")

def generate_account_number(db: Session = Depends(get_db)) -> str:
    while True:
        number = "".join(str(secrets.randbelow(10)) for _ in range(10))
        exists = db.scalar(
            select(Account.id).where(Account.account_number == number)
        )
        if not exists:
            return number