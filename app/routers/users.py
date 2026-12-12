#CRUD Routers to tie everything together
from fastapi import FastAPI, Query, Path, APIRouter, Depends, HTTPException, status
from typing import Annotated, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..utils import hash_password, verify_hashed_password
from .. import models, schemas, database
from ..schemas import UserRead
from ..database import get_db

user_router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@user_router.get("", status_code=status.HTTP_200_OK, response_model=List[UserRead], name="users:get-all-users")
def get_all_users(
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
    db: Session = Depends(get_db)
) -> List[UserRead]:
    #offset cannot be greater than x
    #limit cannot be greater than len of ids or less than or equal to 0
    return db.scalars(
        select(models.User)
        .order_by(models.User.id)
        .offset(offset)
        .limit(limit)
    ).all()

@user_router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=UserRead, name="users:get-user")
def get_user(user_id: Annotated[int, Path()], db: Session=Depends(get_db)) -> UserRead:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with `user_id` {user_id}, not found")
    return user

@user_router.post("", status_code=status.HTTP_201_CREATED, response_model=UserRead, name="users:post-user")
def create_user(user: schemas.UserCreate, db: Session=Depends(get_db)) -> UserRead:
    user.password = hash_password(user.password)

    new_user = models.User(**user.model_dump()) #type error if these don't match schemas EXACTLY
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@user_router.patch("/{user_id}", status_code=status.HTTP_200_OK, response_model=UserRead, name="users:patch-user")
def update_user(user_id: Annotated[int, Path()], user_in: schemas.UserUpdate, db: Session = Depends(get_db)) -> UserRead:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with `user_id` {user_id}, not found")
    for field, value in user_in.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user

@user_router.delete("/{user_id}", response_model=UserRead)
def delete_user(user_id: Annotated[int, Path()], db: Session = Depends(get_db)) -> UserRead:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with `user_id` {user_id}, not found")
    data = UserRead.model_validate(user)
    db.delete(user)
    db.commit()
    return data