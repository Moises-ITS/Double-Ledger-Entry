#How data is stored is PostgreSQL
from sqlalchemy import Identity, String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from decimal import *

Base = declarative_base()

class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True, index=True)
    account_type: Mapped[str]
    account_number: Mapped[int] = mapped_column(unique=True, nullable=False)
    entries: Mapped[List['LedgerEntry']] = relationship(back_populates="account")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Transfer(Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True) 
    entries: Mapped[List["LedgerEntry"]] = relationship(back_populates="transfer")
    amount: Mapped[Decimal]
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    transfer_to: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    transfer_from: Mapped[int] = mapped_column(ForeignKey("accounts.id"))

class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True, index=True)
    account: Mapped["Account"] = relationship(back_populates="entries")
    transfer: Mapped["Transfer"] = relationship(back_populates="entries")
    amount: Mapped[Decimal]
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    transfer_id: Mapped[int] = mapped_column(ForeignKey("transfers.id"), index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)