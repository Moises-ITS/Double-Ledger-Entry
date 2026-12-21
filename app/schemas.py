#How data enters and leaves API
#Pydantic schemas allow user to control which fields clients receive(different from models)
from datetime import datetime
from pydantic import BaseModel, SecretStr, EmailStr, Field, ConfigDict
from typing import Literal, List
from decimal import *
import uuid

class LedgerEntryBase(BaseModel):
    transfer_id: uuid.UUID
    account_id: uuid.UUID
    amount: Decimal

class LedgerEntryRead(LedgerEntryBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

#--------------------------------------------------------------------------

class AccountBase(BaseModel):
    account_type: Literal["saving", "checking", "system"] = "checking"

class AccountRead(AccountBase):
    id: uuid.UUID
    account_number: str
    created_at: datetime
    entries: List[LedgerEntryRead] = []

    model_config = ConfigDict(from_attributes=True)

#---------------------------------------------------------------------------

class TransferBase(BaseModel):
    idempotency_key: str
    transfer_to: uuid.UUID
    transfer_from: uuid.UUID
    amount: Decimal

class TransferRead(TransferBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

#---------------------------------------------------------------------------