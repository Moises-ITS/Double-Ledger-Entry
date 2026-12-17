from fastapi import FastAPI, Query, Path, APIRouter, Depends, HTTPException, status
from typing import Annotated, List
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..utils import hash_password, verify_hashed_password
from ..schemas import AccountBase, TransferBase, LedgerEntryBase, AccountRead, AccountCreated, LedgerEntryRead
from ..models import Account, Transfer, LedgerEntry
from ..database import get_db

account_router = APIRouter(
    prefix="/accounts",
    tags=["accounts"]
)

@account_router.get("", status_code=status.HTTP_200_OK, response_model=List[AccountRead], name="accounts:get-all-accounts")
async def get_all_accounts(
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
    offset: Annotated[int, Query(ge=0)] = 0,
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Account)
        .order_by(Account.id)
        .offset(offset)
        .limit(limit)
    ).all()
@account_router.get("/{account_id}", status_code=status.HTTP_200_OK, response_model=AccountRead, name="accounts:get-account")
async def get_account(account_id: Annotated[int, Path()], db: Session = Depends(get_db)):
    account = db.get(Account, account_id) #account.account_type becomes modifiable
    if not account:
        raise HTTPException(status_code=404, detail=f"Resource id: {account_id} not found")
    return account

@account_router.get("/{account_id}/entries", status_code=status.HTTP_200_OK, response_model=List[LedgerEntryRead], name="accounts:get-account-entries")
async def get_account_entries(
    account_id: Annotated[int, Path()],
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
    db: Session = Depends(get_db)
):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Account id {account_id} not found")
    if not account.entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Account entries for Account ID {account_id} not found")
    return db.scalars(
        select(LedgerEntry)
        .where(LedgerEntry.account_id == account_id)
        .order_by(LedgerEntry.created_at.desc(), LedgerEntry.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

@account_router.get("/{account_id}/balance", status_code=status.HTTP_200_OK, name="accounts:get-account-balance")
async def get_account_balance(
    account_id: Annotated[int, Path()],
    db: Session = Depends(get_db)
):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Account {account_id} not found")
    return db.scalar(
        select(func.coalesce(func.sum(LedgerEntry.amount), 0))
        .where(LedgerEntry.account_id == account_id)
    )

@account_router.post("", status_code=status.HTTP_201_CREATED, response_model=AccountRead, name="accounts:created-account")
async def created_account(account: AccountCreated, db: Session = Depends(get_db)):
    new_account = Account(**account.model_dump())
    try:
        db.add(new_account)
        db.commit()
        db.refresh(new_account)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User data conflicts with database constraints"
        )
    return new_account
# @user_router.patch("/{user_id}", status_code=status.HTTP_200_OK, response_model=UserRead, name="users:patch-user")
# def update_user(user_id: Annotated[int, Path()], user_in: schemas.UserUpdate, db: Session = Depends(get_db)) -> UserRead:
#     user = db.get(models.User, user_id)
#     if not user:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with `user_id` {user_id}, not found")
#     for field, value in user_in.model_dump(exclude_unset=True).items():
#         setattr(user, field, value)
#     db.commit()
#     db.refresh(user)
#     return user

# @user_router.delete("/{user_id}", response_model=UserRead)
# def delete_user(user_id: Annotated[int, Path()], db: Session = Depends(get_db)) -> UserRead:
#     user = db.get(models.User, user_id)
#     if not user:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with `user_id` {user_id}, not found")
#     data = UserRead.model_validate(user)
#     db.delete(user)
#     db.commit()
#     return data