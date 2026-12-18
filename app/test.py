"""Concurrency check: 100 parallel $5 withdrawals against a $100 checking account.

Account layout:
  CHECKING (1) - normal account, must never go below zero
  SYSTEM   (2) - unlimited source/sink of money

Expected with a correct overdraft guard: exactly 20 transfers succeed and
CHECKING ends at 0.
"""
import asyncio
import uuid
from decimal import Decimal

import httpx

BASE = "http://localhost:8000/api"
CHECKING, SYSTEM = 1, 2
STARTING_BALANCE = Decimal("100.00")
WITHDRAWAL = Decimal("5.00")
ATTEMPTS = 100


async def get_balance(client: httpx.AsyncClient, account_id: int) -> Decimal:
    r = await client.get(f"{BASE}/accounts/{account_id}/balance")
    if r.status_code != 200:
        raise RuntimeError(f"balance lookup for account {account_id} failed: {r.status_code} {r.text}")
    return Decimal(str(r.json()))


async def transfer(client: httpx.AsyncClient, src: int, dst: int, amount: Decimal) -> httpx.Response:
    return await client.post(f"{BASE}/transfers", json={
        "transfer_from": src,
        "transfer_to": dst,
        "amount": str(amount),
        "idempotency_key": str(uuid.uuid4()),  # unique, or they'd dedupe
    })


async def reset_checking(client: httpx.AsyncClient) -> None:
    """Move money between SYSTEM and CHECKING so CHECKING holds exactly STARTING_BALANCE."""
    diff = STARTING_BALANCE - await get_balance(client, CHECKING)
    if diff == 0:
        return
    src, dst = (SYSTEM, CHECKING) if diff > 0 else (CHECKING, SYSTEM)
    r = await transfer(client, src, dst, abs(diff))
    if r.status_code != 201:
        raise RuntimeError(f"reset transfer failed: {r.status_code} {r.text}")


async def main() -> None:
    async with httpx.AsyncClient(timeout=30) as client:
        await reset_checking(client)
        print(f"checking balance before: {await get_balance(client, CHECKING)}")

        responses = await asyncio.gather(
            *(transfer(client, CHECKING, SYSTEM, WITHDRAWAL) for _ in range(ATTEMPTS))
        )
        codes = [r.status_code for r in responses]
        succeeded = codes.count(201)
        balance = await get_balance(client, CHECKING)

        print(f"succeeded={succeeded} balance={balance}")
        print(f"status codes: { {c: codes.count(c) for c in set(codes)} }")

        expected = int(STARTING_BALANCE / WITHDRAWAL)
        assert succeeded == expected, f"expected {expected} successes, got {succeeded}"
        assert balance == 0, f"expected balance 0, got {balance}"
        print("PASS")


if __name__ == "__main__":
    asyncio.run(main())
