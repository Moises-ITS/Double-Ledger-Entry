from fastapi import FastAPI, Query, Path, APIRouter, Depends, HTTPException, status
from typing import Annotated, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..utils import hash_password, verify_hashed_password
from .. import models, schemas, database
from ..schemas import UserRead
from ..database import get_db

user_router = APIRouter(
    prefix="/accounts",
    tags=["accounts"]
)

