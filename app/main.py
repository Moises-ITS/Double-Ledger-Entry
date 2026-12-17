import random
from fastapi import (FastAPI,
                    Query,
                    Path,
                    Response,
                    Request,
                    HTTPException,
                    APIRouter
)
from pydantic import BaseModel, Field, AfterValidator, EmailStr
from datetime import datetime, timezone, date
from typing import Annotated
from sqlalchemy.exc import SQLAlchemyError
from fastapi.responses import JSONResponse, RedirectResponse
from app.routers.accounts import account_router
from app.routers.transfers import transfer_router

app = FastAPI()
app.include_router(account_router, prefix="/api")
app.include_router(transfer_router, prefix="/api")

#model_config = {"extra": "forbid"}
#NOTE: JSON Only accepts strings as keys in a dictionary

@app.get("/")
def root():
    return {"message": "Hello World"}

@app.get("/health")
def health():
    return {"status": "ok"}