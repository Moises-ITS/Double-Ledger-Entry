#How data enters and leaves API
#Pydantic schemas allow user to control which fields clients receive(different from models)
from datetime import datetime
from pydantic import BaseModel, SecretStr, EmailStr, Field, ConfigDict
from typing import Literal
from decimal import *

class AccountBase(BaseModel):
    account_type: Literal["saving", "checking"] = "checking"
    account_number: int
    balance: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TransferBase(BaseModel):
    idempotency_key: str
    transfer_to: int
    transfer_from: int
    amount: Decimal
    created_at: datetime

class LedgerEntryBase(BaseModel):
    transfer_id: int
    account: int
    account: int
    transfer: int
    created_at: datetime