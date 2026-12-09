#CRUD Routers to tie everything together
from fastapi import FastAPI, Query, APIRouter, Depends, HTTPException, status
from typing import Annotated
from sqlalchemy.orm import Session
from ..database import get_db, get_user_details, create_user_db
from ..schemas import UserBase, UserCreate, UserRead
from ..models import User
user_router = APIRouter(
    prefix="/users",
    tags=["users"]
)

#Use authentication, HTTPS/TLS everywhere, authorization, Validate and sanatize inputs, rate limit + quota(long term)
#versioning, caching, keep servers stateless, filter/paginate, offload heavy tasks asynchronously and use message queue(RabbitMQ,)
#Kafka, prevent N+1, indice columns corrects, use connection pooling, tests

#Common Edge Cases
'''
Null/empty fields, Type checking or 0/1 instead of bools, Unicode/emoji/special characters/UTF-8, boundaries(0, negatives
MAX_INT, floating point), dates for daylight savings/leap years, duplicate requests(idempotency), race condition, invalid
state transition(two users buying last item in stock or withdrawing remainig account balance or refunding order without
paid), when 3rd party service dies it should die gracefully with 502 bad gateway, ect. empty endpoints should return []
200 OK without 404, Out of bounds pagination, Cursor drift on shifting data if record is deleted or inserted, BOLA/IDOR 
swapping your info for someone elses (ex. /users/123/orders -> /users/456/orders), expired/revoked/malformed tokens, privillege
escelation via extra fields
'''

@user_router.get("")
def get_all_users(limit: Annotated[int, Query()] = 10, offset: Annotated[int, Query()] = 0):
    pass

@user_router.get("/{user_id}")
def get_user(user_id):
    try:
        get_user_details(user_id)
    except Exception as e:
        raise e
    return {"Success": 200}
@user_router.post("", response_model=UserRead)
async def create_user(user_in: UserCreate, db: Session=Depends(get_db)):
    user = User(
        name=user_in.name,
        username=user_in.username,
        email=user_in.email,
        password=user_in.password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

