# Run:  uvicorn receiver:app --port 9000
import hashlib
import hmac
from dotenv import load_dotenv
import os
from fastapi import FastAPI, Header, HTTPException, Request

load_dotenv()

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")  # must match worker.py

app = FastAPI()
seen_ids: set[str] = set()  # in memory only; a real service would store these in a DB


@app.post("/webhook")
async def receive(request: Request, x_signature: str = Header()):
    body = await request.body()

    # 1. Check the signature: did this really come from our ledger?
    expected = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(status_code=401, detail="bad signature")

    event = await request.json()

    # 2. Skip duplicates: retries can deliver the same event twice
    if event["id"] in seen_ids:
        print(f"duplicate, skipping {event['id']}")
        return {"ok": True}
    seen_ids.add(event["id"])

    # 3. Do the actual work (here we just print instead of sending an email)
    print(f"got {event['type']}: {event['data']}")
    return {"ok": True}