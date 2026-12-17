#How data enters and leaves API
#Pydantic schemas allow user to control which fields clients receive(different from models)
from datetime import datetime
from pydantic import BaseModel, SecretStr, EmailStr, Field, ConfigDict
from typing import Literal, List
from decimal import *

class LedgerEntryBase(BaseModel):
    transfer_id: int
    account_id: int
    amount: Decimal

class LedgerEntryRead(LedgerEntryBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

#--------------------------------------------------------------------------

class AccountBase(BaseModel):
    account_type: Literal["saving", "checking", "system"] = "checking"
    account_number: int

class AccountCreated(AccountBase):
    pass

class AccountRead(AccountBase):
    id: int
    created_at: datetime
    entries: List[LedgerEntryRead] = []

    model_config = ConfigDict(from_attributes=True)

#---------------------------------------------------------------------------

class TransferBase(BaseModel):
    idempotency_key: str
    transfer_to: int
    transfer_from: int
    amount: Decimal

class TransferRead(TransferBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

#---------------------------------------------------------------------------