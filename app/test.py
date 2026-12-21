<<<<<<< HEAD
import asyncio, uuid, httpx
from decimal import Decimal

BASE = "http://localhost:8000"
ALICE, BOB = 2, 3

async def send(client):
    r = await client.post(f"{BASE}/transfers", json={
        "transfer_from": ALICE, "transfer_to": BOB, "amount": "5.00", "idempotency_key": str(uuid.uuid4()),
    })
    return r.status_code

async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        codes = await asyncio.gather(*(send(client) for _ in range(100)))
        bal = (await client.get(f"{BASE}/accounts/{ALICE}/balance")).json()["balance"]
        print(f"succeeded={codes.count(201)} balance={bal}")
        assert codes.count(201) == 20
        assert Decimal(bal) == 0

asyncio.run(main())