#How data enters and leaves API
#Pydantic schemas allow user to control which fields clients receive(different from models)
from datetime import datetime
from pydantic import BaseModel, SecretStr, EmailStr, Field, ConfigDict
from typing import Literal

class AccountBase(BaseModel):
    

class UserBase(BaseModel):
    username: str = Field(max_length=50)
    email: EmailStr = Field(max_length=255)

class UserCreate(UserBase):
    password: str = Field(max_length=60)

class UserUpdate(BaseModel):
    username: str | None = None
    email: EmailStr | None = None

class UserRead(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

#-------------------------------------------------

class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)
    
#---------------------------------------------
class PostBase(BaseModel):
    title: str
    description: str
    likes: int

class PostRead(PostBase):
    id: int
    created_at: datetime

#-------------------------------------------------

class CommentBase(BaseModel):
    text: str
    likes: int

class CommentRead(CommentBase):
    id: int
    created_at: datetime

#---------------------------------------------------------
class Pagination(BaseModel):
    limit: int = Field(10, ge=1)
    offset: int = Field(0, ge=0)

class Filters(BaseModel):
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: set[str] = set()