import hashlib
import hmac
import json
import time
import httpx
from sqlalchemy import select
from app.database import SessionLocal
from app.models import OutboxEvent
from dotenv import load_dotenv
import os

load_dotenv()

WEBHOOK_URL = os.getenv("WEBHOOK_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")  # must match receiver.py

def sign(body: bytes) -> str:
    return hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
def send(event: OutboxEvent) -> bool:
    body = json.dumps({
        "id": str(event.id),
        "type": event.event_type,
        "data": event.payload,
    }).encode()

    headers = {
        "Content-Type": "application/json",
        "X-Signature": sign(body)
    }
    try:
        response = httpx.post(WEBHOOK_URL, content=body, headers=headers, timeout=5)
        return response.status_code == 200
    except httpx.HTTPError:
        return False

def process_one() -> bool:
    with SessionLocal() as db:
        event = db.scalars(
            select(OutboxEvent)
            .where(OutboxEvent.sent.is_(False))
            .order_by(OutboxEvent.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        ).first()

        if event is None:
            return False

        if send(event):
            event.sent = True
            db.commit()  # marked sent
            print(f"sent {event.id}")
            return True

        db.rollback()  # leave it unsent; we'll try again next loop
        print(f"failed {event.id}, will retry")
        return False


if __name__ == "__main__":
    print("worker started")
    while True:
        if not process_one():
            time.sleep(2)  # nothing sent: wait a bit before checking again