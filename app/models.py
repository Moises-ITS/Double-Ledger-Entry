#How data is stored is PostgreSQL
from sqlalchemy import JSON, Identity, String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from decimal import Decimal
import uuid

Base = declarative_base()

class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(Identity(), primary_key=True, index=True, default=uuid.uuid4)
    account_type: Mapped[str]
    account_number: Mapped[str] = mapped_column(unique=True, nullable=False)
    entries: Mapped[List['LedgerEntry']] = relationship(back_populates="account")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Transfer(Base):
    __tablename__ = "transfers"

    id: Mapped[uuid.UUID] = mapped_column(Identity(), primary_key=True, index=True)
    idempotency_key: Mapped[uuid.UUID] = mapped_column(String(64), unique=True) 
    entries: Mapped[List["LedgerEntry"]] = relationship(back_populates="transfer")
    amount: Mapped[Decimal]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    transfer_to: Mapped[uuid.UUID] = mapped_column(ForeignKey("accounts.id"))
    transfer_from: Mapped[uuid.UUID] = mapped_column(ForeignKey("accounts.id"))

class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id: Mapped[uuid.UUID] = mapped_column(Identity(), primary_key=True, index=True)
    account: Mapped["Account"] = relationship(back_populates="entries")
    transfer: Mapped["Transfer"] = relationship(back_populates="entries")
    amount: Mapped[Decimal]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    transfer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("transfers.id"), index=True)
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("accounts.id"), index=True)

class OutboxEvent(Base):
    __tablename__ = "outbox"

    id: Mapped[uuid.UUID] = mapped_column(Identity(), primary_key=True, default=uuid.UUID)
    event_type: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON)
    sent: Mapped[bool] = mapped_column(default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())